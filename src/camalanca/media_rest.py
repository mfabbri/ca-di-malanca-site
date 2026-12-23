"""Explicit, guarded WordPress REST media access for T04.

Import and construction do not perform I/O. The first call verifies WordPress
identity and the authenticated account's ``upload_files`` capability.
"""
from http.client import HTTPException, HTTPSConnection
import json
import re
from urllib.parse import urlencode, urlsplit
from uuid import uuid4

from .client import ClientError, Target, unique_object
from .media_metadata import media_description
from .media_inventory import inventory_snapshot
from .staging import _basic_authorization, _ProtectedIndex


_MAX_RESPONSE = 1_000_000
_MAX_UPLOAD = 20 * 1024 * 1024


class _WordPressMediaClient:
    """Callable uploader for ``apply_media_plan`` using HTTPS and app passwords.

    ``credentials`` is a zero-argument callable returning ``(username,
    application_password)`` from the caller's protected credential store.
    Network use occurs only when this object is called by an explicit apply.
    """

    def __init__(self, target: Target, credentials, *, connect=HTTPSConnection):
        if not isinstance(target, Target) or not callable(credentials) or not callable(connect):
            raise ClientError("Target, custodia credenziali e trasporto HTTPS richiesti.")
        self.target = target
        self.credentials = credentials
        self.connect = connect
        parts = urlsplit(target.wordpress_url)
        self._host = parts.hostname
        self._port = parts.port or 443
        self._prefix = parts.path.rstrip("/")
        self._authorization = None
        self._verified = False

    def _request(self, method, route, *, query=None, body=None, content_type=None, include_headers=False):
        params = {"rest_route": route}
        params.update(query or {})
        path = self._prefix + "/?" + urlencode(params)
        headers = {"Accept": "application/json"}
        if self._authorization:
            headers["Authorization"] = self._authorization
        if body is not None:
            headers["Content-Type"] = content_type
            headers["Content-Length"] = str(len(body))
        connection = None
        try:
            connection = self.connect(self._host, self._port, timeout=self.target.timeout_seconds)
            connection.request(method, path, body=body, headers=headers)
            response = connection.getresponse()
            if 300 <= response.status < 400:
                raise ClientError("Redirect REST rifiutato.")
            status = response.status
            raw = response.read(_MAX_RESPONSE + 1)
            if len(raw) > _MAX_RESPONSE:
                raise ClientError("Risposta REST oltre il limite.")
            if status == 401 and method == "GET" and route == "/" and not self._authorization:
                types = [v for k, v in response.getheaders() if k.lower() == "content-type"]
                if len(types) == 1 and types[0].partition(";")[0].strip().lower() == "application/json":
                    error = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
                    if isinstance(error, dict) and error.get("code") == "rest_not_logged_in":
                        raise _ProtectedIndex("Indice REST richiede autenticazione.")
            if status < 200 or status >= 300:
                raise ClientError(f"Errore REST HTTP {status}.")
            content_type_header = [v for k, v in response.getheaders()
                                   if k.lower() == "content-type"]
            if (len(content_type_header) != 1 or
                    content_type_header[0].partition(";")[0].strip().lower() != "application/json"):
                raise ClientError("Risposta REST non JSON.")
            data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
            return (data, response.getheaders()) if include_headers else data
        except ClientError:
            raise
        except (TimeoutError, OSError, HTTPException, UnicodeError, ValueError, RecursionError):
            raise ClientError("Trasporto HTTPS media fallito o risposta non valida.") from None
        finally:
            if connection is not None:
                try:
                    connection.close()
                except OSError:
                    pass

    def _verify_account(self):
        if self._verified:
            return
        try:
            self._verify_account_impl()
        finally:
            if not self._verified:
                self._authorization = None

    def _load_authorization(self):
        try:
            pair = self.credentials()
        except Exception:
            raise ClientError("Lettura della credenziale media non riuscita.") from None
        if type(pair) not in (tuple, list) or len(pair) != 2:
            raise ClientError("Credenziale media non valida.")
        username, password = pair
        self._authorization = _basic_authorization(username, password)
        return username

    def _verify_account_impl(self):
        username = None
        try:
            index = self._request("GET", "/")
        except _ProtectedIndex:
            username = self._load_authorization()
            index = self._request("GET", "/")
        try:
            if (not isinstance(index, dict) or index.get("url", "").rstrip("/") != self.target.wordpress_url
                    or index.get("home", "").rstrip("/") != self.target.home_url
                    or "wp/v2" not in index.get("namespaces", [])):
                raise ValueError()
        except (AttributeError, TypeError, ValueError):
            raise ClientError("Identità WordPress media non verificata.") from None
        if username is None:
            username = self._load_authorization()
        account = self._request("GET", "/wp/v2/users/me", query={
            "context": "edit", "_fields": "username,capabilities",
        })
        capabilities = account.get("capabilities") if isinstance(account, dict) else None
        if (not isinstance(account, dict) or account.get("username") != username
                or not isinstance(capabilities, dict) or capabilities.get("upload_files") is not True):
            self._authorization = None
            raise ClientError("Identità account o capability upload_files non verificate.")
        self._verified = True


class WordPressMediaUploader(_WordPressMediaClient):
    """Explicit guarded upload through the WordPress REST API."""

    def __call__(self, content, metadata):
        """Upload one validated asset and return the apply_media_plan response."""
        if (not isinstance(content, bytes) or not content or len(content) > _MAX_UPLOAD
                or not isinstance(metadata, dict)):
            raise ClientError("Payload media oltre il limite o non valido.")
        filename, mime = metadata.get("filename"), metadata.get("mime")
        if (not isinstance(filename, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,199}", filename)
                or not isinstance(mime, str) or not re.fullmatch(r"[a-z0-9.+-]+/[a-z0-9.+-]+", mime)):
            raise ClientError("Nome o MIME media non validi.")
        fields = {
            "alt_text": metadata.get("alt", ""),
            "caption": metadata.get("caption", ""),
            "description": media_description(metadata) if "source_id" in metadata else metadata.get("rights", ""),
        }
        for key, value in fields.items():
            if not isinstance(value, str) or len(value) > (2200 if key == "description" else 2000) or any(c in value for c in "\r\n\x00"):
                raise ClientError("Metadati media non validi.")
        self._verify_account()

        boundary = "camalanca-" + uuid4().hex
        chunks = []
        for key, value in fields.items():
            chunks.extend((f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"\r\n\r\n".encode(),
                           value.encode("utf-8"), b"\r\n"))
        chunks.extend((f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{filename}\"\r\n"
                       f"Content-Type: {mime}\r\n\r\n".encode(), content,
                       b"\r\n", f"--{boundary}--\r\n".encode()))
        response = self._request("POST", "/wp/v2/media", body=b"".join(chunks),
                                 content_type=f"multipart/form-data; boundary={boundary}")
        try:
            attachment_id = response["id"]
            media_url = response["source_url"]
            parts = urlsplit(media_url)
            if (type(attachment_id) is not int or attachment_id < 1
                    or parts.scheme != "https" or parts.hostname != self._host
                    or parts.port not in (None, 443) or parts.username is not None or parts.password is not None
                    or parts.query or parts.fragment):
                raise ValueError()
        except (KeyError, TypeError, ValueError):
            raise ClientError("Risposta upload media non coerente con il target.") from None
        return {"id": attachment_id, "url": media_url}


class WordPressMediaInventory(_WordPressMediaClient):
    """Collect a bounded, authenticated inventory using GET only.

    The resulting metadata snapshot does not verify remote file bytes.
    """

    def _request(self, method, route, **kwargs):
        if method != "GET" or kwargs.get("body") is not None:
            raise ClientError("Il lettore media consente solo GET.")
        return super()._request(method, route, **kwargs)

    @staticmethod
    def _pagination(headers):
        result = []
        for name in ("x-wp-total", "x-wp-totalpages"):
            values = [value for key, value in headers if key.lower() == name]
            if len(values) != 1 or not isinstance(values[0], str) or not re.fullmatch(r"[0-9]{1,6}", values[0]):
                raise ClientError("Paginazione media assente o non valida.")
            result.append(int(values[0]))
        return result

    def collect(self, expected):
        if not isinstance(expected, list) or len(expected) > 5000:
            raise ClientError("Metadati media attesi non validi.")
        seen = set()
        for media in expected:
            media_description(media)
            if media["source_id"] in seen:
                raise ClientError("Identità media duplicata.")
            seen.add(media["source_id"])
        if urlsplit(self.target.allowed_origin).port not in (None, 443):
            raise ClientError("Origine media non valida.")
        self._verify_account()
        pages, totals, last_id = [], None, 0
        number = 1
        while True:
            records, headers = self._request("GET", "/wp/v2/media", include_headers=True, query={
                "context": "edit", "per_page": self.target.per_page, "page": number,
                "orderby": "id", "order": "asc",
                "_fields": "id,source_url,mime_type,alt_text,caption,description",
            })
            total, count = self._pagination(headers)
            size = self.target.per_page
            if (total > 5000 or count != (total + size - 1) // size
                    or max(1, count) > self.target.max_pages
                    or (totals is not None and totals != (total, count))
                    or not isinstance(records, list)
                    or len(records) != min(size, max(0, total - (number - 1) * size))):
                raise ClientError("Inventario media incompleto o modificato durante la lettura.")
            totals = total, count
            for record in records:
                item_id = record.get("id") if isinstance(record, dict) else None
                if type(item_id) is not int or not last_id < item_id <= 2**63 - 1:
                    raise ClientError("Ordine o identità degli allegati non validi.")
                last_id = item_id
            pages.append(dict(page=number, total=total, total_pages=count, records=records))
            if number >= max(1, count):
                break
            number += 1
        export = dict(origin=self.target.allowed_origin, per_page=self.target.per_page, pages=pages)
        return inventory_snapshot(export, expected, origin=self.target.allowed_origin)

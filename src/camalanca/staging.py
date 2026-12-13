"""Candidato T03a in sola lettura, separato dai comandi offline."""
from base64 import b64encode
from http.client import HTTPException, HTTPSConnection
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit

from .client import Client, ClientError, Response, Target, bounded_int, unique_object


_MAX_JSON_BYTES = 2_000_000


class _StagingTransport:
    def __init__(self, target, connect):
        self.target = target
        self.parts = urlsplit(target.wordpress_url)
        self.connect = connect
        self.authorization = None

    def get(self, url, *, timeout):
        root = self.target.rest_url
        if not url.startswith(root + "/"):
            raise ClientError("Destinazione fuori dal target staging.")
        route, _, query = url[len(root):].partition("?")
        if route == "/" and not query:
            return self._request(url, route, {"_fields": "url,home,namespaces"}, timeout)
        if self.authorization is None or not re.fullmatch(r"/wp/v2/pages(?:/[1-9][0-9]*)?", route):
            raise ClientError("Lettura fuori perimetro o account staging non verificato.")
        return self._request(url, route, dict(parse_qsl(query)), timeout, self.authorization)

    def verify_account(self, username, password):
        if (not isinstance(username, str) or not username or ":" in username
                or not isinstance(password, str)):
            raise ClientError("Credenziale staging non valida.")
        password = password.replace(" ", "")
        if not password or not password.isascii() or not password.isalnum():
            raise ClientError("Password applicazione staging non valida.")
        try:
            encoded = b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
        except UnicodeError:
            raise ClientError("Credenziale staging non valida.") from None
        authorization = f"Basic {encoded}"
        route = "/wp/v2/users/me"
        result = self._request(
            self.target.rest_url + route, route,
            {"context": "edit", "_fields": "username,capabilities"},
            self.target.timeout_seconds, authorization,
        )
        data = result.body
        if result.status != 200 or not isinstance(data, dict) or data.get("username") != username:
            raise ClientError("Identità dell’account staging non verificata.")
        capabilities = data.get("capabilities")
        if not isinstance(capabilities, dict) or capabilities.get("edit_pages") is not True:
            raise ClientError("Capability edit_pages non verificata.")
        self.authorization = authorization

    def _request(self, url, route, params, timeout, authorization=None):
        path = self.parts.path + "/?" + urlencode({**params, "rest_route": route})
        headers = {"Accept": "application/json"}
        if authorization is not None:
            headers["Authorization"] = authorization
        connection = None
        try:
            connection = self.connect(self.parts.hostname, self.parts.port or 443, timeout=timeout)
            connection.request("GET", path, headers=headers)
            response = connection.getresponse()
            status = response.status
            if 300 <= status < 400:
                raise ClientError("Redirect staging rifiutato.")
            if status != 200:
                return Response(status, {}, None, url)
            result_headers = {}
            for key, value in response.getheaders():
                key = key.lower()
                if key not in {"content-type", "content-length", "x-wp-totalpages"}:
                    continue
                if key in result_headers:
                    raise ClientError("Header HTTP duplicati o ambigui.")
                result_headers[key] = value
            if result_headers.get("content-type", "").partition(";")[0].strip().lower() != "application/json":
                raise ClientError("Risposta staging non JSON.")
            body = response.read(_MAX_JSON_BYTES + 1)
            if len(body) > _MAX_JSON_BYTES:
                raise ClientError("Risposta JSON staging oltre il limite.")
            length = result_headers.get("content-length")
            if length is not None and (not re.fullmatch(r"[0-9]+", length)
                                       or (length.lstrip("0") or "0") != str(len(body))):
                raise ClientError("Lunghezza della risposta HTTPS staging non valida.")
            return Response(status, result_headers, json.loads(
                body.decode("utf-8"), object_pairs_hook=unique_object), url)
        except TimeoutError:
            raise ClientError("Timeout HTTPS staging; nessun tentativo automatico.") from None
        except (OSError, HTTPException, ValueError, RecursionError):
            raise ClientError("Trasporto HTTPS o JSON staging non valido.") from None
        finally:
            if connection is not None:
                try:
                    connection.close()
                except OSError:
                    # Preserve the response or the redacted request error.
                    pass


def verify_staging(target, page_id, credentials, *, connect=HTTPSConnection):
    """Verifica il target staging autorizzato e restituisce soli esiti redatti.

    Il chiamante seleziona il Target da configurazione fidata, verifica i gate
    esterni e fornisce una funzione che legge la credenziale dalla custodia.
    """
    if not isinstance(target, Target):
        raise ClientError("Configurazione del target staging non valida.")
    bounded_int(page_id, "page_id", 2**63 - 1)
    transport = _StagingTransport(target, connect)
    client = Client(target, transport)
    client.doctor()
    try:
        pair = credentials()
    except Exception:
        raise ClientError("Lettura della credenziale staging non riuscita.") from None
    if type(pair) not in (tuple, list) or len(pair) != 2:
        raise ClientError("Credenziale staging non valida.")
    username, password = pair
    transport.verify_account(username, password)
    sample = client._get("/wp/v2/pages", {
        "context": "edit", "per_page": 1, "page": 1, "_fields": "id",
    }).body
    if not isinstance(sample, list) or len(sample) > 1:
        raise ClientError("Risposta elenco pagine non valida.")
    if sample:
        if not isinstance(sample[0], dict):
            raise ClientError("Risposta elenco pagine non valida.")
        bounded_int(sample[0].get("id"), "page_id", 2**63 - 1)

    page = client._get(f"/wp/v2/pages/{page_id}", {
        "context": "edit", "_fields": "id,content.raw",
    }).body
    if not isinstance(page, dict) or type(page.get("id")) is not int or page["id"] != page_id:
        raise ClientError("Risposta pagina non coerente con l’ID richiesto.")
    content = page.get("content")
    if not isinstance(content, dict) or not isinstance(content.get("raw"), str):
        raise ClientError("Contenuto Gutenberg raw mancante o non valido.")
    return {
        "identity": "matched",
        "authentication": "matched",
        "edit_pages": True,
        "pages_list_count": len(sample),
        "page_read": "verified",
    }

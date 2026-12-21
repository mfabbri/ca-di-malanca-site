"""Bounded HTTPS transport for the production adapter. No redirects or retries."""
from http.client import HTTPException, HTTPSConnection
import json
import re
import ssl
from urllib.parse import parse_qsl, urlsplit

from .client import ClientError, Response, checked_url, unique_object
from .staging import _basic_authorization


class ProductionHTTPS:
    def __init__(self, target, credentials, *, connect=HTTPSConnection, context_factory=ssl.create_default_context):
        self.target = checked_url(target)
        self.credentials = credentials
        self.connect = connect
        self.context_factory = context_factory

    def __call__(self, method, url, *, body=None, timeout):
        prefix = self.target + "/wp-json"
        if not isinstance(url, str) or not url.startswith(prefix + "/") or not 1 <= timeout <= 120:
            raise ClientError("Destinazione HTTPS fuori perimetro.")
        route = url[len(prefix):].split("?", 1)[0]
        read_route = re.fullmatch(
            r"/|/wp/v2/(?:users/me|pages(?:/[1-9][0-9]*)?|media)|/camalanca/v1/draft-promotions/[0-9a-f]{32}", route)
        if not ((method == "GET" and read_route and body is None)
                or (method == "POST" and route == "/camalanca/v1/draft-promotions"
                    and "?" not in url and isinstance(body, dict)
                    and body.get("status") == "draft" and body.get("target") == self.target)):
            raise ClientError("Route o metodo fuori perimetro.")
        if any(c in url for c in "\r\n\x00#\\"):
            raise ClientError("URL HTTPS non valido.")
        parts = urlsplit(url)
        try:
            pairs = parse_qsl(parts.query, keep_blank_values=True, strict_parsing=True) if parts.query else []
            query = dict(pairs)
            if len(query) != len(pairs) or set(query) - {
                    "_fields", "context", "status", "orderby", "order", "per_page", "page"}:
                raise ValueError()
            if (("context" in query and query["context"] != "edit")
                    or ("status" in query and query["status"] != "any")
                    or ("orderby" in query and query["orderby"] != "id")
                    or ("order" in query and query["order"] != "asc")
                    or ("_fields" in query and not re.fullmatch(r"[a-z_,]+", query["_fields"]))
                    or ("per_page" in query and not re.fullmatch(r"[1-9][0-9]?|100", query["per_page"]))
                    or ("page" in query and not re.fullmatch(r"[1-9][0-9]{0,3}", query["page"]))):
                raise ValueError()
        except ValueError:
            raise ClientError("Parametri HTTPS fuori perimetro.") from None
        try:
            username, password = self.credentials()
            authorization = _basic_authorization(username, password)
            headers = {"Accept": "application/json", "Authorization": authorization}
            data = None
            if body is not None:
                data = json.dumps(body, ensure_ascii=False, allow_nan=False).encode("utf-8")
                if len(data) > 2_000_000:
                    raise ValueError()
                headers["Content-Type"] = "application/json"
            conn = self.connect(parts.hostname, parts.port or 443, timeout=timeout,
                                context=self.context_factory())
            try:
                path = parts.path + ("?" + parts.query if parts.query else "")
                conn.request(method, path, body=data, headers=headers)
                response = conn.getresponse()
                pairs = response.getheaders()
                response_headers = {k.lower(): v for k, v in pairs}
                if len(response_headers) != len(pairs) or response.status != 200:
                    raise ValueError()
                if "application/json" not in response_headers.get("content-type", "").lower():
                    raise ValueError()
                raw = response.read(2_000_001)
                if len(raw) > 2_000_000:
                    raise ValueError()
                payload = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
                return Response(response.status, response_headers, payload, url)
            finally:
                conn.close()
        except (OSError, HTTPException, ValueError, TypeError, UnicodeError, RecursionError):
            raise ClientError("Trasporto HTTPS produzione non verificato; nessun retry.") from None

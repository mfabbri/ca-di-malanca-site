"""Contratto REST GET con trasporto iniettato; nessun client di rete in T03."""
from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Protocol
from urllib.parse import urlencode, urlsplit


class ClientError(Exception):
    """Errore presentabile senza URL, payload o credenziali."""


def checked_url(value: str) -> str:
    if not isinstance(value, str) or re.search(r"[\s\\\x00-\x1f\x7f]", value):
        raise ClientError("URL HTTPS non valido nella configurazione.")
    try:
        parts = urlsplit(value)
        port = parts.port
    except ValueError:
        raise ClientError("URL HTTPS non valido nella configurazione.") from None
    if (parts.scheme != "https" or not parts.hostname or parts.username is not None
            or parts.password is not None or "?" in value or "#" in value
            or not parts.netloc.isascii() or port == 0
            or any(segment in (".", "..") for segment in parts.path.split("/"))
            or "%" in parts.netloc or "%" in parts.path or "//" in parts.path):
        raise ClientError("URL HTTPS non valido nella configurazione.")
    return value.rstrip("/")


def origin(value: str) -> tuple:
    parts = urlsplit(value)
    return (parts.scheme, parts.hostname, parts.port or 443)


def bounded_int(value, name: str, maximum: int) -> int:
    if type(value) is not int or not 1 <= value <= maximum:
        raise ClientError(f"Valore non valido: {name}.")
    return value


@dataclass(frozen=True)
class Target:
    wordpress_url: str
    home_url: str
    rest_url: str
    allowed_origin: str
    timeout_seconds: float = 10
    per_page: int = 20
    max_pages: int = 10

    def __post_init__(self):
        for key in ("wordpress_url", "home_url", "rest_url", "allowed_origin"):
            object.__setattr__(self, key, checked_url(getattr(self, key)))
        if urlsplit(self.allowed_origin).path:
            raise ClientError("allowed_origin deve indicare solo l’origine HTTPS.")
        if any(origin(getattr(self, key)) != origin(self.allowed_origin)
               for key in ("wordpress_url", "home_url", "rest_url")):
            raise ClientError("Origine del target non consentita.")
        if self.rest_url != self.wordpress_url + "/wp-json":
            raise ClientError("REST URL non coerente con l’installazione attesa.")
        if (type(self.timeout_seconds) not in (int, float)
                or not 0 < self.timeout_seconds <= 60):
            raise ClientError("Timeout non valido (massimo 60 secondi).")
        bounded_int(self.per_page, "per_page", 100)
        bounded_int(self.max_pages, "max_pages", 100)


def load_target(path: Path, environment: str) -> Target:
    try:
        data = read_json(path, 64_000)
        config = data["environments"][environment]
        return Target(**config)
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        raise ClientError("Configurazione o ambiente non validi.") from None


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Chiavi JSON duplicate.")
    return result


def read_json(path: Path, limit: int):
    with path.open("rb") as stream:
        content = stream.read(limit + 1)
    if len(content) > limit:
        raise ValueError("File JSON oltre il limite.")
    return json.loads(content.decode("utf-8"), object_pairs_hook=unique_object)


@dataclass(frozen=True)
class Response:
    status: int
    headers: dict
    body: object
    url: str


class Transport(Protocol):
    def get(self, url: str, *, timeout: float) -> Response: ...


class FixtureTransport:
    """Risposte sintetiche per URL esatto; nessun fallback alla rete."""

    def __init__(self, path: Path, target: Target):
        self.responses = {}
        try:
            data = read_json(path, 2_000_000)
            responses = data["responses"]
            if not isinstance(responses, list):
                raise ValueError()
            for entry in responses:
                if (not isinstance(entry, dict)
                        or type(entry.get("status", 200)) is not int
                        or not 100 <= entry.get("status", 200) <= 599
                        or not isinstance(entry.get("query", {}), dict)
                        or not isinstance(entry.get("headers", {}), dict)
                        or ("url" in entry and not isinstance(entry["url"], str))
                        or not all(isinstance(key, str) for key in entry.get("headers", {}))
                        or entry.get("error") not in (None, "timeout")):
                    raise ValueError()
                route = entry["path"]
                if not isinstance(route, str) or not re.fullmatch(r"/|/wp/v2/pages(?:/[1-9][0-9]*)?", route):
                    raise ValueError()
                query = urlencode(sorted(entry.get("query", {}).items()))
                url = target.rest_url + route + ("?" + query if query else "")
                if url in self.responses:
                    raise ValueError()
                self.responses[url] = entry
        except (OSError, ValueError, KeyError, TypeError, RecursionError):
            raise ClientError("Fixture HTTP non valide.") from None

    def get(self, url: str, *, timeout: float) -> Response:
        if url not in self.responses:
            raise ClientError("Risposta HTTP simulata mancante; nessun accesso di rete.")
        entry = self.responses[url]
        if entry.get("error") == "timeout":
            raise TimeoutError()
        return Response(entry.get("status", 200), entry.get("headers", {}),
                        entry.get("body"), entry.get("url", url))


class Client:
    LIST_FIELDS = "id,slug,status,title,modified,link,template"
    GET_FIELDS = LIST_FIELDS + ",content"

    def __init__(self, target: Target, transport: Transport):
        self.target = target
        self.transport = transport
        self.verified = False

    def _get(self, route: str, query=None) -> Response:
        if not re.fullmatch(r"/|/wp/v2/pages(?:/[1-9][0-9]*)?", route):
            raise ClientError("Route fuori perimetro.")
        if route != "/" and not self.verified:
            raise ClientError("Identità del target non verificata.")
        querystring = urlencode(sorted((query or {}).items()))
        url = self.target.rest_url + route + ("?" + querystring if querystring else "")
        try:
            result = self.transport.get(url, timeout=self.target.timeout_seconds)
        except TimeoutError:
            raise ClientError("Timeout HTTP; nessun tentativo automatico.") from None
        except OSError:
            raise ClientError("Trasporto HTTP fallito.") from None
        if result.url != url or 300 <= result.status < 400:
            raise ClientError("Redirect o destinazione inattesa: richiesta interrotta.")
        if result.status in (401, 403):
            raise ClientError("Accesso REST negato.")
        if result.status != 200:
            raise ClientError(f"Errore HTTP {result.status}.")
        return result

    def doctor(self) -> dict:
        self.verified = False
        data = self._get("/").body
        try:
            if (checked_url(data["url"]) != self.target.wordpress_url
                    or checked_url(data["home"]) != self.target.home_url
                    or not isinstance(data["namespaces"], list)
                    or not all(isinstance(namespace, str) for namespace in data["namespaces"])
                    or "wp/v2" not in data["namespaces"]):
                raise ValueError()
        except (ClientError, KeyError, TypeError, ValueError):
            raise ClientError("Identità WordPress o namespace REST inattesi.") from None
        self.verified = True
        return {"mode": "offline", "identity": "matched", "namespace": "wp/v2",
                "authentication": "not_verified", "live_integration": "not_tested"}

    def _ensure_identity(self):
        if not self.verified:
            self.doctor()

    def pages_get(self, page_id: int) -> dict:
        bounded_int(page_id, "page_id", 2**63 - 1)
        self._ensure_identity()
        data = self._get(f"/wp/v2/pages/{page_id}", {
            "context": "edit", "_fields": self.GET_FIELDS}).body
        if not isinstance(data, dict) or type(data.get("id")) is not int or data["id"] != page_id:
            raise ClientError("Risposta pagina non coerente con l’ID richiesto.")
        content = data.get("content")
        if not isinstance(content, dict) or not isinstance(content.get("raw"), str):
            raise ClientError("Contenuto Gutenberg raw mancante o non valido.")
        return {key: data[key] for key in self.GET_FIELDS.split(",") if key in data}

    def pages_list(self) -> list:
        self._ensure_identity()
        pages = []
        seen = set()
        expected_total = None
        for number in range(1, self.target.max_pages + 1):
            result = self._get("/wp/v2/pages", {
                "context": "edit", "per_page": self.target.per_page,
                "page": number, "_fields": self.LIST_FIELDS})
            headers = {key.lower(): str(value) for key, value in result.headers.items()}
            if len(headers) != len(result.headers):
                raise ClientError("Header HTTP duplicati o ambigui.")
            raw_total = headers.get("x-wp-totalpages", "")
            if (len(raw_total) > len(str(self.target.max_pages))
                    or not re.fullmatch(r"0|[1-9][0-9]*", raw_total)):
                raise ClientError("Header di paginazione non valido o assente.")
            total = int(raw_total)
            if total > self.target.max_pages or (expected_total is not None and total != expected_total):
                raise ClientError("Paginazione oltre il limite o cambiata durante la lettura.")
            expected_total = total
            data = result.body
            if (not isinstance(data, list) or len(data) > self.target.per_page
                    or (total == 0 and data) or (total > 0 and not data)):
                raise ClientError("Risposta elenco pagine non valida.")
            for item in data:
                if not isinstance(item, dict):
                    raise ClientError("Risposta elenco pagine non valida.")
                page_id = bounded_int(item.get("id"), "page_id", 2**63 - 1)
                if page_id in seen:
                    raise ClientError("ID duplicato durante la paginazione; ripetere la lettura.")
                seen.add(page_id)
                pages.append({key: item[key] for key in self.LIST_FIELDS.split(",") if key in item})
            if number >= total:
                return pages
        raise ClientError("Limite di paginazione raggiunto.")

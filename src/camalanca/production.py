"""Production promotion adapter with an injected, independently verified transport.

The conditional endpoint is a proposed server contract. Standard WordPress
page POST does not provide atomic idempotent creation.
"""
import re
from hashlib import sha256
from urllib.parse import urlencode

from .client import ClientError, checked_url
from .release_inventory import release_inventory


class ProductionChannel:
    def __init__(self, target, account_id, request, *, timeout=20):
        self.target = checked_url(target)
        if type(account_id) is not int or account_id < 1 or not 1 <= timeout <= 120:
            raise ClientError("Configurazione produzione non valida.")
        self.account_id = account_id
        self.request = request
        self.timeout = timeout
        self.verified = False

    def _call(self, method, route, query=None, body=None):
        query = query or {}
        url = self.target + "/wp-json" + route
        if query:
            url += "?" + urlencode(sorted(query.items()))
        try:
            response = self.request(method, url, body=body, timeout=self.timeout)
        except (OSError, TimeoutError):
            raise ClientError("Trasporto produzione incerto; nessun tentativo automatico.") from None
        if response.url != url or response.status != 200:
            raise ClientError("Risposta produzione inattesa o redirect.")
        return response

    def verify(self):
        self.verified = False
        index = self._call("GET", "/", {"_fields": "url,home,namespaces"}).body
        if (not isinstance(index, dict) or index.get("url") != self.target
                or index.get("home") != self.target or not isinstance(index.get("namespaces"), list)
                or "wp/v2" not in index["namespaces"]):
            raise ClientError("Identità produzione non verificata.")
        account = self._call("GET", "/wp/v2/users/me", {"context": "edit", "_fields": "id,capabilities"}).body
        if (not isinstance(account, dict) or type(account.get("id")) is not int
                or account["id"] != self.account_id or not isinstance(account.get("capabilities"), dict)
                or not all(account["capabilities"].get(k) is True for k in
                           ("edit_pages", "edit_others_pages", "read_private_pages", "upload_files"))):
            raise ClientError("Account produzione o capacità non verificati.")
        self.verified = True

    def _export(self, route, fields, size=100):
        if not self.verified:
            raise ClientError("Verificare prima il target produzione.")
        batches, total = [], None
        for number in range(1, 5001):
            response = self._call("GET", route, {"context": "edit", "status": "any", "orderby": "id",
                                                "order": "asc", "per_page": size, "page": number,
                                                "_fields": fields})
            headers = {str(k).lower(): str(v) for k, v in response.headers.items()}
            if len(headers) != len(response.headers):
                raise ClientError("Header inventario ambiguo.")
            raw, raw_pages = headers.get("x-wp-total", ""), headers.get("x-wp-totalpages", "")
            if not all(re.fullmatch(r"0|[1-9][0-9]{0,3}", v) for v in (raw, raw_pages)):
                raise ClientError("Paginazione produzione non valida.")
            count, n = int(raw), int(raw_pages)
            if count > 5000 or n != (count + size - 1) // size or (total is not None and total != count):
                raise ClientError("Inventario produzione variato o oltre il limite.")
            total = count
            if not isinstance(response.body, list) or len(response.body) != min(size, max(0, count - (number - 1) * size)):
                raise ClientError("Pagina inventario incompleta.")
            batches.append({"page": number, "total": count, "total_pages": n, "records": response.body})
            if number >= max(1, n):
                return {"target": self.target, "per_page": size, "pages": batches}
        raise ClientError("Limite paginazione raggiunto.")

    def inventory(self, identities, media_evidence, *, drivehub=None):
        pages = self._export("/wp/v2/pages", "id,slug,status,title,content")
        media = self._export("/wp/v2/media", "id,source_url")
        return release_inventory(pages, identities, media, media_evidence, target=self.target, drivehub=drivehub)

    def create_draft(self, payload, *, verify_contract):
        """Use only the conditional server contract after independent verification.

        This adapter has no live HTTP implementation. The server must atomically
        check the snapshot and operation key, reject collisions and never publish.
        """
        required = {"target", "source_id", "slug", "status", "parent", "content", "title",
                    "operation", "expected_snapshot_sha256"}
        if (not self.verified or not isinstance(payload, dict) or set(payload) not in
                (required, required | {"featured_media"}) or payload["target"] != self.target
                or payload["status"] != "draft" or not isinstance(payload["operation"], str)
                or not re.fullmatch(r"[0-9a-f]{32}", payload["operation"])
                or not isinstance(payload["expected_snapshot_sha256"], str)
                or not re.fullmatch(r"[0-9a-f]{64}", payload["expected_snapshot_sha256"])
                or type(payload["parent"]) is not int or payload["parent"] < 0
                or ("featured_media" in payload and
                    (type(payload["featured_media"]) is not int or payload["featured_media"] < 0))
                or not isinstance(payload["title"], str) or not payload["title"].strip()
                or not isinstance(payload["content"], str)
                or not isinstance(payload["source_id"], str)
                or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", payload["source_id"])
                or not isinstance(payload["slug"], str)
                or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", payload["slug"])):
            raise ClientError("Richiesta bozza produzione non valida.")
        if verify_contract(self.target, self.account_id) is not True:
            raise ClientError("Contratto condizionale non verificato.")
        receipt = self._call("POST", "/camalanca/v1/draft-promotions", body=payload).body
        return self._verify_receipt(receipt, payload)

    def lookup_draft(self, payload):
        """Reconcile a recorded operation without repeating its write."""
        operation = payload.get("operation")
        if (not self.verified or not isinstance(operation, str)
                or not re.fullmatch(r"[0-9a-f]{32}", operation) or payload.get("target") != self.target):
            raise ClientError("Operazione produzione non valida.")
        receipt = self._call("GET", "/camalanca/v1/draft-promotions/" + operation).body
        if receipt == {"operation": operation, "source_id": payload["source_id"], "state": "not_applied"}:
            return None
        return self._verify_receipt(receipt, payload)

    def _verify_receipt(self, receipt, payload):
        if (not isinstance(receipt, dict) or receipt.get("operation") != payload["operation"]
                or receipt.get("source_id") != payload["source_id"]
                or type(receipt.get("id")) is not int or not 1 <= receipt["id"] <= 2**63 - 1):
            raise ClientError("Ricevuta bozza non verificata.")
        page = self._call("GET", "/wp/v2/pages/" + str(receipt["id"]),
                          {"context": "edit", "_fields": "id,slug,status,title,content,parent,featured_media,modified_gmt"}).body
        if (not isinstance(page, dict) or type(page.get("id")) is not int or page["id"] != receipt["id"]
                or page.get("status") != "draft" or page.get("slug") != payload["slug"]
                or type(page.get("parent")) is not int or page["parent"] != payload["parent"]
                or not isinstance(page.get("title"), dict) or page["title"].get("raw") != payload["title"]
                or not isinstance(page.get("modified_gmt"), str) or not page["modified_gmt"].strip()
                or len(page["modified_gmt"]) > 200 or any(c in page["modified_gmt"] for c in "\r\n\x00")
                or not isinstance(page.get("content"), dict) or not isinstance(page["content"].get("raw"), str)
                or sha256(page["content"]["raw"].encode()).digest() != sha256(payload["content"].encode()).digest()
                or ("featured_media" in payload and
                    (type(page.get("featured_media")) is not int or page["featured_media"] != payload["featured_media"]))):
            raise ClientError("Bozza creata o incerta, rilettura non coerente.")
        draft = {"target": self.target, "source_id": payload["source_id"], "id": receipt["id"],
                 "status": "draft", "revision": page["modified_gmt"], "parent_id": page["parent"],
                 "title": page["title"]["raw"], "content_sha256": sha256(page["content"]["raw"].encode()).hexdigest()}
        if "featured_media" in payload:
            draft["featured_media_id"] = page["featured_media"]
        return draft

"""Build a promotion inventory from complete, independently mapped exports."""
from .client import ClientError, checked_url, origin
from .draft_inventory import draft_inventory
from .release import _hash, _id, _text


def release_inventory(pages, identities, media, evidence, *, target, drivehub=None):
    """Validate supplied exports. File hashes and module evidence need independent verification."""
    try:
        target = checked_url(target)
        page_rows = draft_inventory(pages, identities, target=target)["pages"]
        allowed = {"draft", "publish", "private", "pending"}
        if any(row["status"] not in allowed or not row["slug"] for row in page_rows):
            raise ValueError()
        if len({row["slug"] for row in page_rows}) != len(page_rows):
            raise ValueError()
        if (not isinstance(media, dict) or set(media) != {"target", "per_page", "pages"}
                or media["target"] != target or not isinstance(evidence, list) or len(evidence) > 5000):
            raise ValueError()
        size, batches = media["per_page"], media["pages"]
        if type(size) is not int or not 1 <= size <= 100 or not isinstance(batches, list) or not batches:
            raise ValueError()
        records, total = {}, None
        for number, batch in enumerate(batches, 1):
            if not isinstance(batch, dict) or set(batch) != {"page", "total", "total_pages", "records"}:
                raise ValueError()
            count, n = batch["total"], batch["total_pages"]
            if (type(batch["page"]) is not int or batch["page"] != number
                    or type(count) is not int or not 0 <= count <= 5000
                    or type(n) is not int or n != (count + size - 1) // size
                    or max(1, n) != len(batches) or (total is not None and count != total)
                    or not isinstance(batch["records"], list)
                    or len(batch["records"]) != min(size, max(0, count - (number - 1) * size))):
                raise ValueError()
            total = count
            for record in batch["records"]:
                ident, url = record["id"], record["source_url"]
                if type(ident) is not int or not 1 <= ident <= 2**63 - 1 or ident in records:
                    raise ValueError()
                records[ident] = url
        media_rows, sources, ids, urls = [], set(), set(), set()
        for item in evidence:
            if not isinstance(item, dict) or set(item) != {"source_id", "id", "sha256", "url"}:
                raise ValueError()
            ident, url = item["id"], item["url"]
            if (not _id(item["source_id"]) or not _hash(item["sha256"])
                    or type(ident) is not int or ident not in records or records[ident] != url
                    or checked_url(url) != url or origin(url) != origin(target)
                    or (target.split("/", 3)[3:] and not url.startswith(target + "/"))
                    or item["source_id"] in sources or ident in ids or url in urls):
                raise ValueError()
            sources.add(item["source_id"])
            ids.add(ident)
            urls.add(url)
            media_rows.append(dict(item))
        page_ids = {row["id"] for row in page_rows}
        if page_ids & ids:
            raise ValueError()
        result = {"target": target, "pages": [{k: row[k] for k in ("source_id", "id", "slug", "status")}
                                               for row in page_rows],
                  "media": sorted(media_rows, key=lambda row: row["id"])}
        if drivehub is not None:
            if not isinstance(drivehub, list) or not 1 <= len(drivehub) <= 100:
                raise ValueError()
            seen, module_ids = set(), set()
            for row in drivehub:
                if (not isinstance(row, dict)
                        or set(row) != {"source_id", "id", "sha256", "status", "access_evidence", "recovery_evidence"}
                        or not _id(row["source_id"]) or not _hash(row["sha256"])
                        or type(row["id"]) is not int or row["id"] < 1
                        or row["status"] != "active" or not _text(row["access_evidence"])
                        or not _text(row["recovery_evidence"]) or row["source_id"] in seen or row["id"] in module_ids):
                    raise ValueError()
                seen.add(row["source_id"])
                module_ids.add(row["id"])
            result["drivehub"] = sorted(drivehub, key=lambda row: row["source_id"])
        return result
    except (ValueError, KeyError, TypeError, RecursionError):
        raise ClientError("Inventario di promozione incompleto o incoerente.") from None

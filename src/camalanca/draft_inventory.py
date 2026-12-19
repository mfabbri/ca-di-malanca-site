"""Convert explicit WordPress REST exports into T05 snapshots, offline."""
from hashlib import sha256
import re

from .client import ClientError, checked_url, origin, read_json


def draft_inventory(export, identities, *, target):
    """Require a complete paginated export and an independently supplied ID map.

    The caller verifies the provenance and freshness of both inputs.
    """
    try:
        target = checked_url(target)
        if (not isinstance(export, dict) or set(export) != {"target", "per_page", "pages"}
                or export["target"] != target or not isinstance(identities, dict)
                or set(identities) != {"target", "sources"} or identities["target"] != target):
            raise ValueError()
        sources = identities["sources"]
        if not isinstance(sources, list) or len(sources) > 5000:
            raise ValueError()
        mapping, source_ids = {}, set()
        for item in sources:
            if (not isinstance(item, dict) or set(item) != {"id", "source_id"}
                    or type(item["id"]) is not int or not 1 <= item["id"] <= 2**63 - 1
                    or not isinstance(item["source_id"], str)
                    or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", item["source_id"])
                    or item["id"] in mapping or item["source_id"] in source_ids):
                raise ValueError()
            mapping[item["id"]] = item["source_id"]
            source_ids.add(item["source_id"])
        size, pages = export["per_page"], export["pages"]
        if (type(size) is not int or not 1 <= size <= 100 or not isinstance(pages, list)
                or not 1 <= len(pages) <= 5000):
            raise ValueError()
        result, ids, total = [], set(), None
        for number, page in enumerate(pages, 1):
            if not isinstance(page, dict) or set(page) != {"page", "total", "total_pages", "records"}:
                raise ValueError()
            count, page_count = page["total"], page["total_pages"]
            if (type(page["page"]) is not int or page["page"] != number
                    or type(count) is not int or not 0 <= count <= 5000
                    or type(page_count) is not int or page_count != (count + size - 1) // size
                    or max(1, page_count) != len(pages) or (total is not None and count != total)):
                raise ValueError()
            total = count
            records = page["records"]
            if not isinstance(records, list) or len(records) != min(size, max(0, count - (number - 1) * size)):
                raise ValueError()
            for record in records:
                if not isinstance(record, dict):
                    raise ValueError()
                ident, slug, status = record["id"], record["slug"], record["status"]
                title, content = record["title"]["raw"], record["content"]["raw"]
                if (type(ident) is not int or not 1 <= ident <= 2**63 - 1 or ident in ids
                        or not isinstance(slug, str) or not isinstance(status, str)
                        or not re.fullmatch(r"[a-z0-9_-]+", status)
                        or not isinstance(title, str) or not isinstance(content, str)):
                    raise ValueError()
                ids.add(ident)
                result.append({"id": ident, "source_id": mapping.get(ident), "slug": slug,
                               "status": status, "title": title,
                               "content_sha256": sha256(content.encode("utf-8")).hexdigest()})
        if not set(mapping).issubset(ids):
            raise ValueError()
        return {"pages": sorted(result, key=lambda item: item["id"])}
    except (ValueError, KeyError, TypeError, UnicodeError, RecursionError):
        raise ClientError("Inventario bozze incompleto o incoerente con il target.") from None


def load_draft_inventory(export_path, identities_path, *, target):
    try:
        export = read_json(export_path, 20_000_000)
        identities = read_json(identities_path, 1_000_000)
    except (OSError, ValueError, UnicodeError, RecursionError):
        raise ClientError("Export o mapping bozze non leggibili.") from None
    return draft_inventory(export, identities, target=target)

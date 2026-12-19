"""Validate a complete, explicitly supplied REST export without network access."""
from .client import ClientError, read_json
from .media_metadata import attachment_snapshot, media_description


def inventory_snapshot(export, expected, *, origin):
    """Convert context=edit media pages with WordPress pagination headers.

    The export is evidence supplied by the caller, not proof of target identity
    or remote file bytes. Require every page and consistent totals.
    """
    try:
        if not isinstance(export, dict) or set(export) != {"origin", "per_page", "pages"}:
            raise ValueError()
        if export["origin"] != origin:
            raise ValueError()
        size = export["per_page"]
        pages = export["pages"]
        if type(size) is not int or not 1 <= size <= 100 or not isinstance(pages, list) or not 1 <= len(pages) <= 5000:
            raise ValueError()
        if not isinstance(expected, list) or len(expected) > 5000 or len({x["source_id"] for x in expected}) != len(expected):
            raise ValueError()
        for item in expected:
            media_description(item)
        records, ids = [], set()
        total = None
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
            batch = page["records"]
            if not isinstance(batch, list) or len(batch) != min(size, max(0, count - (number - 1) * size)):
                raise ValueError()
            for record in batch:
                if not isinstance(record, dict) or type(record.get("id")) is not int or record["id"] < 1 or record["id"] in ids:
                    raise ValueError()
                ids.add(record["id"])
                records.append(record)
        return attachment_snapshot(records, expected, origin=origin)
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError):
        raise ClientError("Inventario REST incompleto, ambiguo o incoerente con il target.") from None


def load_inventory(export_path, expected_path, *, origin):
    try:
        export = read_json(export_path, 20_000_000)
        expected = read_json(expected_path, 2_000_000)
    except (OSError, ValueError, UnicodeError, RecursionError):
        raise ClientError("Export REST o metadati attesi non validi.") from None
    return inventory_snapshot(export, expected, origin=origin)

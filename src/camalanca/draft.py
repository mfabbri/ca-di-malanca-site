"""Piano locale T05 per una pagina, basato su un'istantanea esplicita."""

from hashlib import sha256
import json
import re
import stat

from .client import ClientError, read_json
from .preview import preview_source


_PAGE_FIELDS = {"id", "source_id", "slug", "title", "status", "content_sha256"}


def _digest(data):
    encoded = json.dumps(data, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
    return sha256(encoded.encode("ascii")).hexdigest()


def _read_snapshot(path):
    try:
        if not stat.S_ISREG(path.stat().st_mode):
            raise ValueError()
        snapshot = read_json(path, 2_000_000)
        if not isinstance(snapshot, dict) or set(snapshot) != {"pages"}:
            raise ValueError()
        pages = snapshot["pages"]
        if not isinstance(pages, list) or len(pages) > 5000:
            raise ValueError()
        for page in pages:
            if not isinstance(page, dict) or set(page) != _PAGE_FIELDS:
                raise ValueError()
            source_id = page["source_id"]
            if source_id is not None and (not isinstance(source_id, str)
                                          or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", source_id)):
                raise ValueError()
            if (type(page["id"]) is not int or not 1 <= page["id"] <= 2**63 - 1
                    or not isinstance(page["slug"], str)
                    or not isinstance(page["title"], str)
                    or not isinstance(page["status"], str)
                    or not re.fullmatch(r"[a-z0-9_-]+", page["status"])
                    or not isinstance(page["content_sha256"], str)
                    or not re.fullmatch(r"[0-9a-f]{64}", page["content_sha256"])):
                raise ValueError()
        ids = {page["id"] for page in pages}
        mapped = [page["source_id"] for page in pages if page["source_id"] is not None]
        if len(ids) != len(pages) or len(set(mapped)) != len(mapped):
            raise ValueError()
        return sorted(pages, key=lambda page: page["id"])
    except (OSError, ValueError, RecursionError):
        raise ClientError("Istantanea delle pagine non valida o ambigua.") from None


def plan_draft(source, snapshot, *, media_plan=None):
    proposal = {"status": "draft", **preview_source(source, media_plan=media_plan)}
    pages = _read_snapshot(snapshot)
    existing = next((page for page in pages if page["source_id"] == proposal["source_id"]), None)
    if existing is not None and existing["status"] != "draft":
        raise ClientError("La pagina con questo source_id non è una bozza.")
    if any(page is not existing and page["slug"].lower() == proposal["slug"] for page in pages):
        raise ClientError("Slug già presente nell’istantanea per una pagina diversa.")

    action = "create"
    if existing is not None:
        fields = ("slug", "title", "content_sha256")
        action = "unchanged" if all(existing[field] == proposal[field] for field in fields) else "update"
    return {
        "action": action,
        "page_id": existing["id"] if existing is not None else None,
        "snapshot_sha256": _digest(pages),
        "proposal_sha256": _digest(proposal),
        "proposal": proposal,
    }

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


def reconcile_draft(plan, snapshot):
    """Classify a planned draft against a fresh snapshot without writing."""
    try:
        proposal = plan["proposal"]
        if (set(plan) != {"action", "page_id", "snapshot_sha256", "proposal_sha256", "proposal"}
                or plan["action"] not in ("create", "update", "unchanged")
                or not isinstance(proposal, dict)
                or set(proposal) != {"status", "source_id", "slug", "title", "type", "content", "content_sha256"}
                or proposal.get("status") != "draft"
                or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", proposal["source_id"])
                or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", proposal["slug"])
                or len(proposal["slug"]) > 80
                or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", proposal["type"])
                or len(proposal["type"]) > 80
                or not isinstance(proposal["title"], str) or not proposal["title"].strip()
                or len(proposal["title"]) > 200 or re.search(r"[\r\n\x00]", proposal["title"])
                or not isinstance(proposal["content"], str) or not proposal["content"].strip()
                or sha256(proposal["content"].encode("utf-8")).hexdigest() != proposal["content_sha256"]
                or _digest(proposal) != plan["proposal_sha256"]
                or not re.fullmatch(r"[0-9a-f]{64}", plan["snapshot_sha256"])
                or (plan["page_id"] is not None and
                    (type(plan["page_id"]) is not int or not 1 <= plan["page_id"] <= 2**63 - 1))
                or (plan["action"] == "create") != (plan["page_id"] is None)):
            raise ValueError()
    except (KeyError, TypeError, ValueError, RecursionError):
        raise ClientError("Piano bozza non valido o alterato.") from None
    pages = _read_snapshot(snapshot)
    match = next((p for p in pages if p["source_id"] == proposal["source_id"]), None)
    if _digest(pages) == plan["snapshot_sha256"]:
        expected = "create" if match is None else (
            "unchanged" if all(match[k] == proposal[k] for k in ("slug", "title", "content_sha256")) else "update")
        if (plan["action"] != expected or plan["page_id"] != (match["id"] if match else None)
                or (match is not None and match["status"] != "draft")):
            raise ClientError("Piano bozza incoerente con l’istantanea originale.")
    if any(p is not match and p["slug"].lower() == proposal["slug"] for p in pages):
        raise ClientError("Slug in conflitto nella riconciliazione della bozza.")
    if match is not None and (match["status"] != "draft" or
                               (plan["page_id"] is not None and match["id"] != plan["page_id"])):
        raise ClientError("Identità o stato della bozza cambiati.")
    if match is not None and all(match[k] == proposal[k] for k in ("slug", "title", "content_sha256")):
        state = "unchanged" if plan["action"] == "unchanged" else "recovered"
    elif _digest(pages) == plan["snapshot_sha256"]:
        state = "not_applied"
    else:
        raise ClientError("Istantanea cambiata senza esito riconciliabile; revisione necessaria.")
    return {"state": state, "page_id": match["id"] if match else None,
            "proposal_sha256": plan["proposal_sha256"], "snapshot_sha256": _digest(pages)}


def diff_draft(plan, snapshot):
    """Summarize field changes without returning editorial text."""
    observed = reconcile_draft(plan, snapshot)
    pages = _read_snapshot(snapshot)
    if _digest(pages) != observed["snapshot_sha256"]:
        raise ClientError("Istantanea cambiata durante il confronto.")
    match = next((p for p in pages if p["source_id"] == plan["proposal"]["source_id"]), None)
    fields = ("slug", "title", "content_sha256")
    if observed["state"] in ("recovered", "unchanged"):
        changed = []
    elif match is None:
        changed = list(fields)
    else:
        changed = [key for key in fields if match[key] != plan["proposal"][key]]
    return dict(observed, changed_fields=changed)


def plan_draft_batch(sources, snapshot, *, media_plan=None):
    """Plan independent drafts against one snapshot, rejecting batch collisions."""
    if not isinstance(sources, (list, tuple)) or not 1 <= len(sources) <= 100:
        raise ClientError("Lotto bozze non valido.")
    plans, identities, slugs, snapshot_hash = [], set(), set(), None
    for source in sources:
        plan = plan_draft(source, snapshot, media_plan=media_plan)
        proposal = plan["proposal"]
        if (proposal["source_id"] in identities or proposal["slug"] in slugs
                or (snapshot_hash is not None and snapshot_hash != plan["snapshot_sha256"])):
            raise ClientError("Identità, slug o istantanea in conflitto nel lotto bozze.")
        identities.add(proposal["source_id"])
        slugs.add(proposal["slug"])
        snapshot_hash = plan["snapshot_sha256"]
        plans.append(plan)
    plans.sort(key=lambda plan: plan["proposal"]["source_id"])
    result = {"snapshot_sha256": snapshot_hash, "plans": plans}
    return dict(result, batch_sha256=_digest(result))


def reconcile_draft_batch(batch, baseline, snapshot):
    """Reconcile partial results against the original and a fresh inventory."""
    try:
        if (not isinstance(batch, dict) or set(batch) != {"snapshot_sha256", "plans", "batch_sha256"}
                or not isinstance(batch["plans"], list) or not 1 <= len(batch["plans"]) <= 100
                or _digest({k: batch[k] for k in ("snapshot_sha256", "plans")}) != batch["batch_sha256"]):
            raise ValueError()
        results, sources, slugs = [], set(), set()
        original, current = _read_snapshot(baseline), _read_snapshot(snapshot)
        expected = {page["id"]: page for page in original}
        current_sources = {page["source_id"]: page for page in current if page["source_id"] is not None}
        original_sources = {page["source_id"]: page for page in original if page["source_id"] is not None}
        for plan in batch["plans"]:
            observed = reconcile_draft(plan, baseline)
            source, slug = plan["proposal"]["source_id"], plan["proposal"]["slug"]
            if (source in sources or slug in slugs or plan["snapshot_sha256"] != batch["snapshot_sha256"]
                    or observed["snapshot_sha256"] != _digest(original)
                    or observed["state"] not in ("not_applied", "unchanged")):
                raise ValueError()
            sources.add(source)
            slugs.add(slug)
            before, after = original_sources.get(source), current_sources.get(source)
            proposal = plan["proposal"]
            if after == before:
                state = "unchanged" if plan["action"] == "unchanged" else "not_applied"
            elif (after is not None and after["status"] == "draft"
                  and (before is None or after["id"] == before["id"])
                  and all(after[k] == proposal[k] for k in ("slug", "title", "content_sha256"))):
                if after["id"] in expected and (before is None or after["id"] != before["id"]):
                    raise ValueError()
                if before is not None:
                    del expected[before["id"]]
                expected[after["id"]] = after
                state = "recovered"
            else:
                raise ValueError()
            results.append({"source_id": source, "page_id": after["id"] if after else None, "state": state})
        if [item["source_id"] for item in results] != sorted(sources):
            raise ValueError()
        if sorted(expected.values(), key=lambda page: page["id"]) != current:
            raise ValueError()
    except (ValueError, KeyError, TypeError, RecursionError):
        raise ClientError("Lotto bozze non valido o alterato.") from None
    return {"batch_sha256": batch["batch_sha256"], "snapshot_sha256": _digest(current), "items": results}

"""Offline planning for private DriveHub visual comparisons. No network access."""
from hashlib import sha256
import json
import re


def comparison_plan(images, pages):
    """Plan private galleries using explicit image identities and page placements.

    Inputs contain pseudonymous source IDs and observed revisions. Existing module
    IDs may be supplied for reuse. The result never authorizes a write.
    """
    if not isinstance(images, list) or not images or not isinstance(pages, list) or not pages:
        raise ValueError("Immagini e pagine richieste.")
    by_id, digests, modules = {}, set(), set()
    for image in images:
        if not isinstance(image, dict):
            raise ValueError("Immagine non valida.")
        key, digest = image.get("source_id"), image.get("sha256")
        module = image.get("module_id")
        if (not isinstance(key, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", key)
                or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
                or key in by_id or digest in digests
                or (module is not None and (type(module) is not int or module < 1 or module in modules))):
            raise ValueError("Identità immagine ambigua.")
        by_id[key] = {"source_id": key, "sha256": digest, "module_id": module,
                      "action": "reuse" if module is not None else "create_private_module"}
        digests.add(digest)
        if module is not None:
            modules.add(module)
    result, page_ids, used = [], set(), set()
    for page in pages:
        if not isinstance(page, dict):
            raise ValueError("Pagina non valida.")
        key, revision, placements = page.get("page_id"), page.get("revision_sha256"), page.get("images")
        if (type(key) is not int or key < 1 or key in page_ids
                or not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{64}", revision)
                or not isinstance(placements, list) or not placements
                or any(not isinstance(p, str) or p not in by_id for p in placements)
                or len(set(placements)) != len(placements)):
            raise ValueError("Mapping pagina ambiguo.")
        page_ids.add(key)
        used.update(placements)
        result.append({"page_id": key, "revision_sha256": revision, "images": placements.copy(),
                       "action": "create_private_copy"})
    if used != set(by_id):
        raise ValueError("Immagini senza collocazione.")
    plan = {"images": [by_id[k] for k in sorted(by_id)],
            "pages": sorted(result, key=lambda p: p["page_id"])}
    digest = sha256(json.dumps(plan, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return {"state": "offline_only", "plan_sha256": digest, **plan}

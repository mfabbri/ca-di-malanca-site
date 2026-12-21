"""Prepare reviewed private-page replacements from supplied snapshots only."""
import re

from .drivehub_batch import check_revision_baseline
from .drivehub_html_plan import html_placement_plan
from .drivehub_replacement import digest


def reviewed_batch(pages, approvals, placements, media):
    """Validate a complete reviewed baseline and explicit media mappings.

    Approvals bind page IDs and raw content hashes. Media entries bind a
    content hash to a module ID. Supplied evidence does not authorize writes.
    """
    if not all(isinstance(v, dict) and v for v in (pages, approvals, placements, media)):
        raise ValueError("Snapshot, approvazioni e mapping richiesti.")
    if set(pages) != set(approvals) or set(pages) != set(placements):
        raise ValueError("Perimetro delle pagine diverso.")
    observed, expected, ids = {}, {}, set()
    for key, page in pages.items():
        approval = approvals[key]
        if not isinstance(page, dict) or not isinstance(approval, dict):
            raise ValueError("Pagina non valida.")
        pid, content = page.get("id"), page.get("content")
        raw = content.get("raw") if isinstance(content, dict) else None
        if (type(pid) is not int or pid < 1 or pid in ids
                or approval.get("id") != pid or page.get("status") != "private"
                or not isinstance(raw, str)):
            raise ValueError("Identità o stato della pagina non valido.")
        ids.add(pid)
        observed[key] = digest(raw)
        expected[key] = approval.get("sha256")
    check_revision_baseline(expected, observed)
    results, module_hashes = {}, {}
    for key, page in pages.items():
        items = placements[key]
        if not isinstance(items, list) or not items:
            raise ValueError("Collocazioni richieste.")
        resolved = []
        for item in items:
            if not isinstance(item, dict):
                raise ValueError("Collocazione non valida.")
            placement = dict(item)
            if item.get("action") == "replace":
                digest_key = item.get("sha256")
                if not isinstance(digest_key, str) or not re.fullmatch(r"[0-9a-f]{64}", digest_key):
                    raise ValueError("Hash media non valido.")
                mapping = media.get(digest_key)
                if not isinstance(mapping, dict) or mapping.get("src") != item.get("src"):
                    raise ValueError("Mapping media assente o diverso.")
                module = mapping.get("module_id")
                if type(module) is not int or module < 1:
                    raise ValueError("Modulo non verificato.")
                if module in module_hashes and module_hashes[module] != digest_key:
                    raise ValueError("Modulo associato a immagini diverse.")
                module_hashes[module] = digest_key
                placement["module_id"] = module
            resolved.append(placement)
        result = html_placement_plan(page["content"]["raw"], observed[key], resolved)
        if result["pending"] or result["content"] is None:
            raise ValueError("Candidato incompleto.")
        results[key] = {"page_id": page["id"], "before_sha256": observed[key], **result}
    return {"state": "offline_only", "write_authorized": False, "pages": results}

"""Validate a complete supplied DriveHub replacement batch offline."""
from html.parser import HTMLParser
import re

from .drivehub_comparison import comparison_plan
from .drivehub_replacement import replacement_plan


def check_revision_baseline(proposed, current):
    """Require the same complete page-key to revision mapping."""
    for revisions in (proposed, current):
        if (not isinstance(revisions, dict) or not revisions
                or any(not isinstance(key, str) or not key
                       or not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value)
                       for key, value in revisions.items())):
            raise ValueError("Base revisioni non valida.")
    if proposed != current:
        raise ValueError("Proposta non allineata alla base corrente.")


class ImageSources(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            sources = [value for key, value in attrs if key == "src"]
            if len(sources) != 1 or not sources[0]:
                raise ValueError("Sorgente immagine ambigua.")
            self.sources.extend(sources)

    handle_startendtag = handle_starttag


def replacement_batch(images, pages):
    """Prepare private page copies from supplied mappings and raw revisions.

    Each image supplies its original src and an existing module ID. Each page
    supplies raw content and placements with source_id and the exact image block.
    Module identity and permissions must be verified separately before any write.
    """
    if not isinstance(images, list) or not isinstance(pages, list):
        raise ValueError("Immagini e pagine richieste.")
    if any(not isinstance(page, dict) for page in pages):
        raise ValueError("Pagina non valida.")
    descriptors = []
    for page in pages:
        placements = page.get("placements")
        if not isinstance(placements, list) or any(not isinstance(p, dict) for p in placements):
            raise ValueError("Collocazioni non valide.")
        descriptors.append({"page_id": page.get("page_id"),
                            "revision_sha256": page.get("revision_sha256"),
                            "images": [p.get("source_id") for p in placements]})
    plan = comparison_plan(images, descriptors)
    if any(not isinstance(i.get("src"), str) or not i["src"] or not i.get("module_id") for i in images):
        raise ValueError("Sorgente e modulo esistente richiesti.")
    by_id = {i["source_id"]: i for i in images}
    if len({i["src"] for i in images}) != len(images):
        raise ValueError("Sorgenti duplicate.")
    results = []
    for page in sorted(pages, key=lambda p: p["page_id"]):
        edits = []
        for placement in page["placements"]:
            image = by_id[placement["source_id"]]
            block = placement.get("block")
            if not isinstance(block, str):
                raise ValueError("Blocco non valido.")
            parser = ImageSources()
            parser.feed(block)
            parser.close()
            if parser.sources != [image["src"]]:
                raise ValueError("Sorgente diversa dal mapping.")
            edits.append({"block": block, "module_id": image["module_id"]})
        result = replacement_plan(page.get("raw"), page["revision_sha256"], page.get("status"), edits)
        results.append({"page_id": page["page_id"], **result})
    return {"state": "offline_only", "comparison_sha256": plan["plan_sha256"], "pages": results}

"""Plan narrowly scoped replacements in supplied HTML without network access."""
from html.parser import HTMLParser
import re

from .drivehub_replacement import digest


class Elements(HTMLParser):
    void = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__()
        self.stack = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            self.images.append([v for k, v in attrs if k == "src"])
        if tag not in self.void:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.void:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in self.stack:
            del self.stack[len(self.stack) - 1 - self.stack[::-1].index(tag):]


def html_placement_plan(raw, revision, placements):
    """Return a candidate only when every replacement has a module ID.

    Retained images remain untouched. Replacements require a simple Gutenberg
    image block with a plain caption. Rendering still needs review.
    """
    if not isinstance(raw, str) or digest(raw) != revision or not isinstance(placements, list):
        raise ValueError("Revisione o collocazioni non valide.")
    edits, pending, retained = [], 0, 0
    for item in placements:
        if not isinstance(item, dict):
            raise ValueError("Collocazione non valida.")
        original, source = item.get("original"), item.get("src")
        if (not isinstance(original, str) or not original.lower().startswith("<img")
                or not isinstance(source, str) or raw.count(original) != 1):
            raise ValueError("Immagine assente o ambigua.")
        tag = Elements()
        tag.feed(original)
        tag.close()
        if tag.images != [[source]] or tag.stack:
            raise ValueError("Sorgente diversa dal mapping.")
        start = raw.index(original)
        end = start + len(original)
        if item.get("action") == "retain":
            if any(start < b and a < end for a, b, _ in edits):
                raise ValueError("Collocazioni sovrapposte.")
            retained += 1
            edits.append((start, end, original))
            continue
        if item.get("action") != "replace":
            raise ValueError("Azione non valida.")
        prefix = raw[:start]
        context = Elements()
        context.feed(prefix)
        if (not context.stack or context.stack[-1] != "figure"
                or any(t in context.stack for t in ("a", "script", "style", "textarea"))):
            raise ValueError("Contesto da verificare manualmente.")
        block_start = prefix.rfind("<!-- wp:image")
        block_end = raw.find("<!-- /wp:image -->", end)
        if block_start < 0 or block_end < 0:
            raise ValueError("Blocco immagine assente.")
        block_end += len("<!-- /wp:image -->")
        block = raw[block_start:block_end]
        pattern = (r'<!-- wp:image(?:\s+\{[^<>]*\})?\s*-->\s*'
                   r'<figure\b[^>]*>\s*' + re.escape(original) +
                   r'\s*(?:<figcaption\b[^>]*>([^<>]*)</figcaption>\s*)?'
                   r'</figure>\s*<!-- /wp:image -->')
        match = re.fullmatch(pattern, block, re.S)
        if not match or any(block_start < b and a < block_end for a, b, _ in edits):
            raise ValueError("Blocco complesso o sovrapposto.")
        start, end = block_start, block_end
        caption = match.group(1)
        module = item.get("module_id")
        if module is None:
            pending += 1
            edits.append((start, end, block))
        elif type(module) is int and module > 0:
            replacement = f'<!-- wp:shortcode -->[drivehub id="{module}"]<!-- /wp:shortcode -->'
            if caption is not None:
                replacement += ('\n<!-- wp:paragraph --><p>' + caption +
                                '</p><!-- /wp:paragraph -->')
            edits.append((start, end, replacement))
        else:
            raise ValueError("Modulo non valido.")
    candidate = raw
    for start, end, replacement in sorted(edits, reverse=True):
        candidate = candidate[:start] + replacement + candidate[end:]
    return {"state": "offline_only", "pending": pending, "retained": retained,
            "content": None if pending else candidate,
            "after_sha256": None if pending else digest(candidate)}

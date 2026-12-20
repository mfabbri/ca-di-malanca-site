"""Prepare private-copy Gutenberg image replacements without contacting WordPress."""
from hashlib import sha256
from html.parser import HTMLParser
import re


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


class ImageBlock(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.images = 0
        self.stack = []
        self.valid = True

    def handle_starttag(self, tag, attrs):
        if tag == "img" and self.stack in ([], ["figure"]):
            self.images += 1
        elif tag == "figure" and not self.stack:
            self.stack.append(tag)
        else:
            self.valid = False

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if self.stack == [tag]:
            self.stack.pop()
        else:
            self.valid = False

    def handle_data(self, data):
        if data.strip():
            self.valid = False

    def handle_comment(self, data):
        self.valid = False

    def handle_decl(self, decl):
        self.valid = False


def replacement_plan(raw, expected_sha256, status, placements):
    """Replace explicitly supplied complete image blocks in a private copy only."""
    if status != "private" or not isinstance(raw, str) or digest(raw) != expected_sha256:
        raise ValueError("Revisione o stato della copia non valido.")
    if not isinstance(placements, list) or not placements:
        raise ValueError("Collocazioni richieste.")
    edits = []
    for item in placements:
        if not isinstance(item, dict):
            raise ValueError("Collocazione non valida.")
        block, module = item.get("block"), item.get("module_id")
        if type(module) is not int or module < 1 or not isinstance(block, str):
            raise ValueError("Modulo o blocco non valido.")
        match = re.fullmatch(r"<!--\s*wp:image(?:\s+\{[^<>]*\})?\s*-->(.*?)<!--\s*/wp:image\s*-->", block, re.S)
        if not match or raw.count(block) != 1:
            raise ValueError("Blocco immagine assente o ambiguo.")
        parser = ImageBlock()
        parser.feed(match.group(1))
        parser.close()
        if not parser.valid or parser.stack or parser.images != 1:
            raise ValueError("Blocco con contenuti da preservare manualmente.")
        start = raw.index(block)
        end = start + len(block)
        if any(start < b and a < end for a, b, _ in edits):
            raise ValueError("Collocazioni sovrapposte.")
        replacement = f'<!-- wp:shortcode -->[drivehub id="{module}"]<!-- /wp:shortcode -->'
        edits.append((start, end, replacement))
    result = raw
    for start, end, replacement in sorted(edits, reverse=True):
        result = result[:start] + replacement + result[end:]
    return {"state": "offline_only", "before_sha256": expected_sha256,
            "after_sha256": digest(result), "content": result, "count": len(edits)}

"""Remove the identified internal review blocks from an approved staging snapshot."""
import hashlib
import re


def content_hash(raw):
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def remove_review_notes(raw, expected_hash):
    if not isinstance(raw, str) or content_hash(raw) != expected_hash:
        raise ValueError("Revisione diversa dalla base approvata.")
    html = re.compile(r"<!--\s*wp:html\s*-->\s*<details\b[^>]*>.*?</details>\s*<!--\s*/wp:html\s*-->", re.I | re.S)
    group = re.compile(r'<!--\s*wp:group\b[^>]*-->\s*<div\b[^>]*class="[^"]*\bpending-box\b[^"]*"[^>]*>.*?</div>\s*<!--\s*/wp:group\s*-->', re.I | re.S)
    rules = [(html, "Registro di provenienza"), (group, "I dati RUNTS sono trascritti"),
             (group, "Struttura proposta: bilanci e rendiconti")]
    spans = []
    for pattern, marker in rules:
        matches = [m for m in pattern.finditer(raw) if marker.casefold() in m.group().casefold()]
        if len(matches) != 1:
            raise ValueError("Nota assente o ambigua.")
        spans.append(matches[0].span())
    spans.sort()
    if any(a[1] > b[0] for a, b in zip(spans, spans[1:])):
        raise ValueError("Note sovrapposte.")
    result = raw
    for start, end in reversed(spans):
        result = result[:start] + result[end:]
    return result

"""Anteprima testuale locale e blocchi Gutenberg da una fonte editoriale."""

from hashlib import sha256
from html import escape
import json
import re
import stat
from urllib.parse import urlsplit

from .client import ClientError, read_json


_FIELDS = {"source_id", "slug", "title", "type", "summary", "markdown"}
_LINK = re.compile(r"\[([^\[\]\n]+)\]\(([^\s()]+)\)")
_LIST_ITEM = re.compile(r"([-+*]|[0-9]{1,9}\.)[ \t]+(\S.*)")


def _read_source(path):
    try:
        if not stat.S_ISREG(path.stat().st_mode):
            raise ValueError()
        source = read_json(path, 256 * 1024)
    except (OSError, ValueError, RecursionError):
        raise ClientError("Fonte editoriale non valida o illeggibile.") from None
    if not isinstance(source, dict) or set(source) != _FIELDS:
        raise ClientError("Campi della fonte editoriale mancanti o non supportati.")
    for field in ("source_id", "slug", "type"):
        pattern = r"[a-z0-9][a-z0-9._-]{0,79}" if field == "source_id" else r"[a-z0-9]+(?:-[a-z0-9]+)*"
        value = source[field]
        if not isinstance(value, str) or len(value) > 80 or not re.fullmatch(pattern, value):
            raise ClientError(f"Campo {field} della fonte non valido.")
    for field, limit in (("title", 200), ("summary", 2000), ("markdown", 64_000)):
        value = source[field]
        if (not isinstance(value, str) or not value.strip() or len(value) > limit
                or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff]", value)):
            raise ClientError(f"Campo {field} della fonte non valido.")
        if field != "markdown" and ("\n" in value or "\r" in value):
            raise ClientError(f"Campo {field} della fonte non valido.")
    return source


def _safe_link(destination):
    if re.fullmatch(r"#[a-zA-Z0-9][a-zA-Z0-9_.:-]*", destination):
        return True
    if re.search(r"[\\\x00-\x1f\x7f]", destination):
        return False
    try:
        url = urlsplit(destination)
        return (url.scheme == "https" and bool(url.hostname) and url.netloc.isascii()
                and url.username is None and url.password is None and url.port != 0)
    except ValueError:
        return False


def _inline(text):
    parts = []
    start = 0
    for link in _LINK.finditer(text):
        parts.append(escape(text[start:link.start()]))
        label, destination = link.groups()
        if _safe_link(destination):
            parts.append(f'<a href="{escape(destination)}">{escape(label)}</a>')
        else:
            parts.append(escape(link[0]))
        start = link.end()
    parts.append(escape(text[start:]))
    return "".join(parts)


def _list(items, kind, gutenberg):
    tag = "ol" if kind == "ordered" else "ul"
    text = [f"<li>{_inline(item)}</li>" for item in items]
    if gutenberg:
        text = [f"<!-- wp:list-item -->\n{item}\n<!-- /wp:list-item -->" for item in text]
    markup = f'<{tag} class="wp-block-list">' + "\n\n".join(text) + f"</{tag}>"
    return ('list {"ordered":true}' if kind == "ordered" else "list"), markup


def _blocks(markdown, gutenberg):
    paragraph = []
    items = []
    list_kind = None
    for line in [*markdown.splitlines(), ""]:
        heading = re.fullmatch(r"(##|###)\s+(\S.*)", line)
        item = _LIST_ITEM.fullmatch(line)
        kind = None
        if item:
            marker = item[1]
            if marker in {"-", "+", "*"}:
                kind = "unordered"
            elif marker == "1." or list_kind == "ordered":
                kind = "ordered"
        if items and list_kind != kind:
            yield _list(items, list_kind, gutenberg)
            items.clear()
            list_kind = None
        if heading or kind or not line.strip():
            if paragraph:
                yield "paragraph", f"<p>{_inline(' '.join(paragraph))}</p>"
                paragraph.clear()
            if kind:
                items.append(item[2].strip())
                list_kind = kind
            elif heading:
                level = len(heading[1])
                block_name = "heading" if level == 2 else 'heading {"level":3}'
                yield block_name, f'<h{level} class="wp-block-heading">{_inline(heading[2].strip())}</h{level}>'
        else:
            paragraph.append(line.strip())


def preview_source(path, *, html=False):
    source = _read_source(path)
    blocks = [("paragraph", f"<p>{escape(source['summary'])}</p>"),
              *_blocks(source["markdown"], gutenberg=not html)]
    if html:
        title = escape(source["title"])
        rendered = "\n".join(markup for _, markup in blocks)
        document = (
            '<!doctype html>\n<html lang="it">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f"<title>{title}</title>\n</head>\n<body>\n<main>\n<h1>{title}</h1>\n"
            f"{rendered}\n</main>\n</body>\n</html>"
        )
        return document.encode("ascii", "xmlcharrefreplace").decode("ascii")
    content = "\n\n".join(
        f"<!-- wp:{name} -->\n{markup}\n<!-- /wp:{name.split()[0]} -->"
        for name, markup in blocks
    )
    return {
        "source_id": source["source_id"],
        "slug": source["slug"],
        "title": source["title"],
        "type": source["type"],
        "content": content,
        "content_sha256": sha256(content.encode("utf-8")).hexdigest(),
    }

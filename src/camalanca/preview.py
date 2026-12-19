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
    if not isinstance(source, dict) or set(source) not in (_FIELDS, _FIELDS | {"media"}):
        raise ClientError("Campi della fonte editoriale mancanti o non supportati.")
    if "media" in source:
        media = source["media"]
        if (not isinstance(media, list) or len(media) > 100
                or any(not isinstance(item, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", item) for item in media)
                or len(set(media)) != len(media)):
            raise ClientError("Riferimenti media della fonte non validi o duplicati.")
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


def preview_source(path, *, html=False, media_plan=None):
    source = _read_source(path)
    blocks = [("paragraph", f"<p>{escape(source['summary'])}</p>"),
              *_blocks(source["markdown"], gutenberg=not html)]
    references = source.get("media", [])
    if references:
        if media_plan is None or not isinstance(media_plan, dict):
            raise ClientError("Riferimenti media presenti senza un piano media verificato.")
        resolved = {}
        for item in media_plan.get("items", []):
            if not isinstance(item, dict):
                continue
            media = item.get("media", {})
            if not isinstance(media, dict):
                continue
            url = media.get("url")
            try:
                parsed_url = urlsplit(url) if isinstance(url, str) else None
                safe_url = (parsed_url is not None and parsed_url.scheme == "https"
                            and bool(parsed_url.hostname) and parsed_url.username is None
                            and parsed_url.password is None and parsed_url.netloc.isascii()
                            and parsed_url.port != 0 and not re.search(r"[\s\\\x00-\x1f\x7f]", url))
            except ValueError:
                safe_url = False
            if (item.get("action") != "reuse" or type(item.get("attachment_id")) is not int
                    or item["attachment_id"] < 1 or not safe_url
                    or media.get("mime") not in ("image/jpeg", "image/png", "image/webp", "application/pdf")
                    or not isinstance(media.get("source_id"), str)
                    or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", media["source_id"])
                    or not isinstance(media.get("alt"), str)):
                continue
            if media["source_id"] in resolved or any(value[0] == item["attachment_id"] for value in resolved.values()):
                raise ClientError("Mapping media duplicato nell’anteprima.")
            resolved[media["source_id"]] = (item["attachment_id"], url, media["alt"], media["mime"])
        if any(ref not in resolved for ref in references):
            raise ClientError("Media non risolto a un allegato riusabile con URL HTTPS.")
        for ref in references:
            attachment_id, url, alt, mime = resolved[ref]
            if mime == "application/pdf":
                label = escape(alt.strip() or "Apri il documento PDF")
                blocks.append(("paragraph", f'<p><a href="{escape(url, quote=True)}">{label}</a></p>'))
                continue
            markup = (f'<figure class="wp-block-image"><img src="{escape(url, quote=True)}" '
                      f'alt="{escape(alt, quote=True)}" class="wp-image-{attachment_id}" /></figure>')
            blocks.append((f'image {{"id":{attachment_id}}}', markup))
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

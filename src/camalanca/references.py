"""Rewrite the restricted Gutenberg image/link forms produced by the renderer."""
from hashlib import sha256
from html import escape, unescape
from html.parser import HTMLParser
import json
import posixpath
import re
from urllib.parse import unquote, urlsplit

from .client import ClientError, checked_url, origin, unique_object
from .release import digest, plan_promotion, release_manifest

_IMAGE = re.compile(
    r'<!-- wp:image \{"id":([1-9][0-9]*)\} -->\n'
    r'(<figure class="wp-block-image"><img src="([^"]*)" alt="([^"]*)" '
    r'class="wp-image-([1-9][0-9]*)" /></figure>)\n<!-- /wp:image -->'
)
_DRIVEHUB = re.compile(r"\[\s*/?\s*drivehub(?=[\s/\]])", re.IGNORECASE)
_DRIVEHUB_MODULE = re.compile(r"""(?<!\[)\[drivehub\s+id\s*=\s*(["'])([1-9][0-9]*)\1\s*/?\s*\](?!\])""", re.IGNORECASE)


def rewrite_drivehub(content, mappings):
    """Rewrite supported shortcodes using the validated promotion plan."""
    by_id = {item["staging_id"]: item["production_id"] for item in mappings}
    seen = set()

    def replace(match):
        old = int(match[2])
        if old not in by_id:
            raise ClientError("Shortcode DriveHub senza mapping verificato in produzione.")
        seen.add(old)
        return f'[drivehub id="{by_id[old]}"]'

    result = _DRIVEHUB_MODULE.sub(replace, content)
    # Reject unsupported syntax and encoded shortcodes as well.
    remaining = _DRIVEHUB_MODULE.sub("", result)
    if _DRIVEHUB.search(unescape(remaining)) or seen != set(by_id):
        raise ClientError("Shortcode DriveHub senza mapping verificato in produzione.")
    return result


def rewrite_images(content, manifest, mappings):
    """Rewrite only the exact image blocks emitted by preview_source."""
    m = release_manifest(manifest)["manifest"]
    if not isinstance(content, str) or sha256(content.encode("utf-8")).hexdigest() != m["content_sha256"]:
        raise ClientError("Contenuto staging diverso dal manifest.")
    by_id = {item["staging_id"]: item for item in mappings}
    expected = {item["staging_id"] for item in m["media"]}
    metadata = {item["staging_id"]: item for item in m["media"]}
    if set(by_id) != expected or len(by_id) != len(mappings):
        raise ClientError("Mapping media incompleto.")
    seen, urls_by_id, ids_by_url = set(), {}, {}

    def replace(match):
        old = int(match[1])
        url = unescape(match[3])
        try:
            if (old not in by_id or old != int(match[5]) or not _within(url, m["staging_target"])
                    or unescape(match[4]) != metadata[old]["alt"]
                    or by_id[old]["source_id"] != metadata[old]["source_id"]
                    or (old in urls_by_id and urls_by_id[old] != url)
                    or (url in ids_by_url and ids_by_url[url] != old)):
                raise ValueError()
        except (ValueError, TypeError):
            raise ClientError("Blocco immagine staging non coerente.") from None
        item = by_id[old]
        seen.add(old)
        urls_by_id[old], ids_by_url[url] = url, old
        new = item["production_id"]
        url = escape(item["production_url"], quote=True)
        return (f'<!-- wp:image {{"id":{new}}} -->\n'
                f'<figure class="wp-block-image"><img src="{url}" alt="{match[4]}" '
                f'class="wp-image-{new}" /></figure>\n<!-- /wp:image -->')

    result = _IMAGE.sub(replace, content)
    if seen != expected or result.count("<!-- wp:image") != len(_IMAGE.findall(content)):
        raise ClientError("Blocchi immagine mancanti o non supportati.")
    return result


def _within(url, target):
    try:
        url, target = checked_url(url), checked_url(target)
        path, root = urlsplit(url).path, urlsplit(target).path.rstrip("/")
        return origin(url) == origin(target) and (path == root or path.startswith(root + "/"))
    except (ClientError, ValueError, TypeError):
        return False


def _staging_reference(url, target):
    """Compare decoded paths as well as origins for residual HTML URLs."""
    try:
        parts, base = urlsplit(url.strip()), urlsplit(target)
        if not parts.netloc:
            if not parts.path.startswith("/") or not base.path.rstrip("/"):
                return False
        else:
            if (parts.scheme or "https").lower() != base.scheme or parts.hostname != base.hostname:
                return False
            if (parts.port or 443) != (base.port or 443):
                return False
        path = parts.path
        for _ in range(5):
            decoded = unquote(path)
            if decoded == path:
                break
            path = decoded
        else:
            raise ClientError("URL nel contenuto non valido.")
        path = posixpath.normpath("/" + path.replace("\\", "/").lstrip("/"))
        root = posixpath.normpath("/" + unquote(base.path).lstrip("/")).rstrip("/")
        return path == root or path.startswith(root + "/")
    except (ValueError, TypeError):
        raise ClientError("URL nel contenuto non valido.") from None


class _ResidualReferences(HTMLParser):
    def __init__(self, target):
        super().__init__(convert_charrefs=True)
        self.target = target

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if not value or key not in ("href", "src", "srcset", "poster", "xlink:href",
                                        "action", "formaction", "data-src", "data-srcset"):
                continue
            urls = [part.strip().split()[0] for part in value.split(",") if part.strip()] if key.endswith("srcset") else [value]
            if any(_staging_reference(url, self.target) for url in urls):
                raise ClientError("Riferimento staging residuo nel contenuto.")

    handle_startendtag = handle_starttag

    def handle_comment(self, data):
        # Gutenberg stores some URLs in block attributes inside HTML comments.
        match = re.fullmatch(r"\s*wp:[a-z0-9/-]+\s+(\{.*\})\s*/?\s*", data, re.S)
        if not match:
            return
        try:
            attributes = json.loads(match[1], object_pairs_hook=unique_object)
        except (ValueError, RecursionError):
            raise ClientError("Attributi del blocco non validi.") from None

        def check(value):
            if isinstance(value, dict):
                for child in value.values():
                    check(child)
            elif isinstance(value, list):
                for child in value:
                    check(child)
            elif isinstance(value, str) and (value.lower().startswith(("/", "https://", "http://"))
                                             and _staging_reference(value, self.target)):
                raise ClientError("Riferimento staging residuo negli attributi del blocco.")

        try:
            check(attributes)
        except RecursionError:
            raise ClientError("Attributi del blocco troppo profondi.") from None


def rewrite_release(manifest, staging, production, approval, content, links):
    """Build draft content from a freshly validated promotion plan.

    Link URLs are supplied as explicit identity-bound observations.
    """
    m = release_manifest(manifest)["manifest"]
    plan = plan_promotion(m, staging, production, approval)
    result = rewrite_images(content, m, plan["media"])
    result = rewrite_drivehub(result, plan.get("drivehub", []))
    expected = set(m["links"])
    try:
        if not isinstance(links, list) or len(links) != len(expected):
            raise ValueError()
        replacements = {}
        sources = set()
        destinations = set()
        for link in links:
            if (not isinstance(link, dict) or set(link) != {"source_id", "production_id", "staging_url", "production_url"}
                    or link["source_id"] not in expected or link["source_id"] in sources
                    or type(link["production_id"]) is not int
                    or plan["links"].get(link["source_id"]) != link["production_id"]
                    or not _within(link["staging_url"], m["staging_target"])
                    or not _within(link["production_url"], m["production_target"])
                    or link["staging_url"] in replacements or link["production_url"] in destinations):
                raise ValueError()
            sources.add(link["source_id"])
            destinations.add(link["production_url"])
            replacements[link["staging_url"]] = link["production_url"]
    except (ValueError, KeyError, TypeError):
        raise ClientError("Mapping URL dei collegamenti non valido.") from None
    seen = set()

    def replace_anchor(anchor):
        def replace_href(match):
            url = unescape(match[2])
            if url in replacements:
                seen.add(url)
                return match[1] + 'href="' + escape(replacements[url], quote=True) + '"'
            return match[0]

        return re.sub(r'(\s)href="([^"]*)"', replace_href, anchor[0])

    result = re.sub(r'<a(?=[\s>])[^>]*>', replace_anchor, result, flags=re.IGNORECASE)
    if seen != set(replacements):
        raise ClientError("Collegamento dichiarato assente dal contenuto.")
    parser = _ResidualReferences(m["staging_target"])
    parser.feed(result)
    parser.close()
    return {"content": result, "content_sha256": sha256(result.encode("utf-8")).hexdigest(),
            "manifest_sha256": plan["manifest_sha256"], "plan_sha256": plan["plan_sha256"]}


def reconcile_promotion(manifest, staging, baseline, current, approval, content, links, draft):
    """Classify a proposed production draft using explicit snapshots. Never write."""
    rewritten = rewrite_release(manifest, staging, baseline, approval, content, links)
    m = release_manifest(manifest)["manifest"]
    plan = plan_promotion(m, staging, baseline, approval)
    try:
        if not isinstance(current, dict) or set(current) != set(baseline):
            raise ValueError()
        if current["target"] != m["production_target"] or not isinstance(current["pages"], list):
            raise ValueError()
        remaining = list(current["pages"])
        if any(not isinstance(row, dict) or type(row.get("id")) is not int
               or not 1 <= row["id"] <= 2**63 - 1 for row in remaining):
            raise ValueError()
        if draft is None:
            state = "not_applied"
        else:
            if (not isinstance(draft, dict)
                    or set(draft) not in (
                        {"target", "source_id", "id", "status", "revision", "content_sha256"}
                        | ({"featured_media_id"} if "featured_media" in m else set())
                        | ({"title"} if "title" in m else set()) | extra
                        for extra in (set(), {"parent_id"}))
                    or (plan["parent_id"] is not None and "parent_id" not in draft)
                    or ("title" in m and draft["title"] != m["title"])
                    or ("parent_id" in draft and
                        (type(draft["parent_id"]) is not int or draft["parent_id"] != (plan["parent_id"] or 0)))
                    or ("featured_media" in m and
                        (type(draft["featured_media_id"]) is not int
                         or draft["featured_media_id"] != plan["featured_media_id"]))
                    or draft["target"] != m["production_target"] or draft["source_id"] != m["source_id"]
                    or type(draft["id"]) is not int or not 1 <= draft["id"] <= 2**63 - 1
                    or draft["status"] != "draft" or draft["content_sha256"] != rewritten["content_sha256"]
                    or not isinstance(draft["revision"], str) or not draft["revision"].strip()
                    or len(draft["revision"]) > 200 or any(c in draft["revision"] for c in "\r\n\x00")
                    or any(row["id"] == draft["id"] for group in ("pages", "media") for row in baseline[group])):
                raise ValueError()
            expected = {"source_id": m["source_id"], "id": draft["id"], "slug": m["slug"], "status": "draft"}
            matches = [row for row in remaining if row == expected]
            if len(matches) != 1:
                raise ValueError()
            remaining.remove(expected)
            state = "recovered"
        if digest(dict(current, pages=remaining)) != digest(baseline):
            raise ValueError()
    except (ValueError, KeyError, TypeError, RecursionError):
        raise ClientError("Promozione non riconciliabile con gli inventari forniti.") from None
    return {"state": state, "source_id": m["source_id"], "draft_id": draft["id"] if draft else None,
            "manifest_sha256": rewritten["manifest_sha256"], "content_sha256": rewritten["content_sha256"]}


def publication_check(manifest, staging, production, promotion_approval, content, links, draft, approval):
    """Verify a separately reviewed production draft. Never publish it."""
    rewritten = rewrite_release(manifest, staging, production, promotion_approval, content, links)
    m = release_manifest(manifest)["manifest"]
    plan = plan_promotion(m, staging, production, promotion_approval)
    try:
        if (not isinstance(draft, dict)
                or set(draft) not in (
                    {"target", "source_id", "id", "status", "revision", "content_sha256"}
                    | ({"featured_media_id"} if "featured_media" in m else set())
                    | ({"title"} if "title" in m else set()) | extra
                    for extra in (set(), {"parent_id"}))
                or (plan["parent_id"] is not None and "parent_id" not in draft)
                or ("title" in m and draft["title"] != m["title"])
                or ("parent_id" in draft and
                    (type(draft["parent_id"]) is not int or draft["parent_id"] != (plan["parent_id"] or 0)))
                or ("featured_media" in m and
                    (type(draft["featured_media_id"]) is not int
                     or draft["featured_media_id"] != plan["featured_media_id"]))
                or draft["target"] != m["production_target"] or draft["source_id"] != m["source_id"]
                or type(draft["id"]) is not int or draft["id"] < 1 or draft["status"] != "draft"
                or not isinstance(draft["revision"], str) or not draft["revision"].strip()
                or len(draft["revision"]) > 200 or any(c in draft["revision"] for c in "\r\n\x00")
                or draft["content_sha256"] != rewritten["content_sha256"]):
            raise ValueError()
        if any(item["id"] == draft["id"] for group in ("pages", "media") for item in production[group]):
            raise ValueError()
        if (not isinstance(approval, dict)
                or set(approval) != {"target", "source_id", "id", "revision", "content_sha256",
                                     "manifest_sha256", "approver"}
                or any(approval[k] != draft[k] for k in ("target", "source_id", "id", "revision", "content_sha256"))
                or type(approval["id"]) is not int or approval["manifest_sha256"] != rewritten["manifest_sha256"]
                or not isinstance(approval["approver"], str) or not approval["approver"].strip()
                or len(approval["approver"]) > 200 or any(c in approval["approver"] for c in "\r\n\x00")):
            raise ValueError()
    except (ValueError, KeyError, TypeError):
        raise ClientError("Bozza produzione o approvazione di pubblicazione non coerente.") from None
    return {"action": "publish_requires_execution_gate", "target": draft["target"], "id": draft["id"],
            "revision": draft["revision"], "content_sha256": draft["content_sha256"],
            "manifest_sha256": rewritten["manifest_sha256"]}

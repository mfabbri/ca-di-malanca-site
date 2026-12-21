"""Offline T07 release manifests and promotion planning. No remote writes."""
import json
import re
from hashlib import sha256
from urllib.parse import urlsplit

from .client import ClientError, checked_url, origin, read_json

_ID = re.compile(r"[a-z0-9][a-z0-9._-]{0,79}\Z")
_HASH = re.compile(r"[0-9a-f]{64}\Z")
_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_FIELDS = {"source_id", "slug", "staging_target", "production_target", "revision",
           "content_sha256", "source_commit", "renderer_version", "theme_version",
           "media", "parent", "links"}
_MEDIA = {"source_id", "sha256", "staging_id", "alt", "caption", "rights", "source"}
_DRIVEHUB = {"source_id", "staging_id", "production_id", "sha256", "rights", "source",
             "access_evidence", "recovery_evidence"}
_DRIVEHUB_OBSERVED = {"source_id", "id", "sha256", "status", "access_evidence", "recovery_evidence"}


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=True,
                             separators=(",", ":")).encode("ascii")).hexdigest()


def _text(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 2000 and not any(c in value for c in "\r\n\x00")


def _id(value):
    return isinstance(value, str) and bool(_ID.fullmatch(value))


def _hash(value):
    return isinstance(value, str) and bool(_HASH.fullmatch(value))


def release_manifest(data):
    """Validate a reviewed package description and return its canonical digest."""
    try:
        if (not isinstance(data, dict) or not _FIELDS <= set(data)
                or set(data) - _FIELDS - {"featured_media", "drivehub", "title"}):
            raise ValueError()
        if "title" in data and not _text(data["title"]):
            raise ValueError()
        if (not _id(data["source_id"]) or not isinstance(data["slug"], str)
                or not _SLUG.fullmatch(data["slug"]) or len(data["slug"]) > 80
                or not _hash(data["content_sha256"])
                or not isinstance(data["source_commit"], str)
                or not re.fullmatch(r"[0-9a-f]{40}", data["source_commit"])
                or not all(_text(data[k]) for k in ("revision", "renderer_version", "theme_version"))):
            raise ValueError()
        for key in ("staging_target", "production_target"):
            if checked_url(data[key]) != data[key]:
                raise ValueError()
            parts = urlsplit(data[key])
            host = f"[{parts.hostname}]" if ":" in parts.hostname else parts.hostname
            canonical_netloc = host + (f":{parts.port}" if parts.port not in (None, 443) else "")
            if parts.netloc != canonical_netloc:
                raise ValueError()
        if data["staging_target"] == data["production_target"]:
            raise ValueError()
        if data["parent"] is not None and (not _id(data["parent"]) or data["parent"] == data["source_id"]):
            raise ValueError()
        links, media = data["links"], data["media"]
        if (not isinstance(links, list) or len(links) > 500 or not all(_id(x) for x in links)
                or len(set(links)) != len(links) or not isinstance(media, list) or len(media) > 100):
            raise ValueError()
        seen, ids = set(), set()
        for item in media:
            if (not isinstance(item, dict) or set(item) != _MEDIA or not _id(item["source_id"])
                    or not _hash(item["sha256"]) or type(item["staging_id"]) is not int or item["staging_id"] < 1
                    or not all(isinstance(item[k], str) and len(item[k]) <= 2000
                               and not any(c in item[k] for c in "\r\n\x00")
                               for k in ("alt", "caption", "rights", "source"))
                    or not _text(item["rights"]) or not _text(item["source"])
                    or item["source_id"] in seen or item["staging_id"] in ids):
                raise ValueError()
            seen.add(item["source_id"])
            ids.add(item["staging_id"])
        if "featured_media" in data and data["featured_media"] is not None and (
                not _id(data["featured_media"]) or data["featured_media"] not in seen):
            raise ValueError()
        if "drivehub" in data:
            modules = data["drivehub"]
            if not isinstance(modules, list) or not 1 <= len(modules) <= 100:
                raise ValueError()
            keys, staging_ids, production_ids = set(), set(), set()
            for item in modules:
                if (not isinstance(item, dict) or set(item) != _DRIVEHUB
                        or not _id(item["source_id"]) or not _hash(item["sha256"])
                        or any(type(item[k]) is not int or item[k] < 1
                               for k in ("staging_id", "production_id"))
                        or not all(_text(item[k]) for k in
                                   ("rights", "source", "access_evidence", "recovery_evidence"))
                        or item["source_id"] in keys or item["staging_id"] in staging_ids
                        or item["production_id"] in production_ids):
                    raise ValueError()
                keys.add(item["source_id"])
                staging_ids.add(item["staging_id"])
                production_ids.add(item["production_id"])
        normalized = dict(data, links=sorted(links), media=sorted(media, key=lambda x: x["source_id"]))
        if "drivehub" in data:
            normalized["drivehub"] = sorted(data["drivehub"], key=lambda x: x["source_id"])
        return {"manifest": normalized, "manifest_sha256": digest(normalized)}
    except (ValueError, TypeError, KeyError, RecursionError):
        raise ClientError("Manifest di rilascio non valido o ambiguo.") from None


def load_release(path):
    try:
        return release_manifest(read_json(path, 1_000_000))
    except (OSError, ValueError, UnicodeError, RecursionError):
        raise ClientError("Manifest di rilascio non leggibile.") from None


def plan_promotion(manifest, staging, production, approval):
    """Plan a new production draft using supplied observations and approval.

    The caller must independently verify the approver and freshness of evidence.
    No credentials, writes, publication or implicit dependency creation.
    """
    release = release_manifest(manifest)
    m, fingerprint = release["manifest"], release["manifest_sha256"]
    try:
        if (not isinstance(approval, dict) or set(approval) != {"manifest_sha256", "revision", "target", "approver"}
                or approval["manifest_sha256"] != fingerprint or approval["revision"] != m["revision"]
                or approval["target"] != m["production_target"] or not _text(approval["approver"])):
            raise ValueError()
        if (not isinstance(staging, dict) or set(staging) != {"target", "source_id", "revision", "content_sha256"}
                or staging != {"target": m["staging_target"], "source_id": m["source_id"],
                               "revision": m["revision"], "content_sha256": m["content_sha256"]}):
            raise ValueError()
        inventory_fields = {"target", "pages", "media"} | ({"drivehub"} if "drivehub" in m else set())
        if (not isinstance(production, dict) or set(production) != inventory_fields
                or production["target"] != m["production_target"]
                or not isinstance(production["pages"], list) or len(production["pages"]) > 5000
                or not isinstance(production["media"], list) or len(production["media"]) > 5000):
            raise ValueError()
        pages, media, page_ids, media_ids, slugs, media_urls = {}, {}, set(), set(), set(), set()
        for p in production["pages"]:
            if (not isinstance(p, dict) or set(p) != {"source_id", "id", "slug", "status"}
                    or (p["source_id"] is not None and not _id(p["source_id"]))
                    or type(p["id"]) is not int or p["id"] < 1
                    or not isinstance(p["slug"], str) or not _SLUG.fullmatch(p["slug"])
                    or p["status"] not in ("draft", "publish", "private", "pending")
                    or (p["source_id"] is not None and p["source_id"] in pages)
                    or p["id"] in page_ids or p["slug"] in slugs):
                raise ValueError()
            if p["source_id"] is not None:
                pages[p["source_id"]] = p
            page_ids.add(p["id"])
            slugs.add(p["slug"])
        for item in production["media"]:
            target_path = urlsplit(m["production_target"]).path.rstrip("/")
            if (not isinstance(item, dict) or set(item) != {"source_id", "id", "sha256", "url"}
                    or not _id(item["source_id"]) or type(item["id"]) is not int or item["id"] < 1
                    or not _hash(item["sha256"]) or checked_url(item["url"]) != item["url"]
                    or origin(item["url"]) != origin(m["production_target"])
                    or (target_path and not (urlsplit(item["url"]).path == target_path
                                             or urlsplit(item["url"]).path.startswith(target_path + "/")))
                    or item["url"] in media_urls
                    or item["source_id"] in media or item["id"] in media_ids or item["id"] in page_ids):
                raise ValueError()
            media[item["source_id"]] = item
            media_ids.add(item["id"])
            media_urls.add(item["url"])
        modules, module_ids = {}, set()
        if "drivehub" in m:
            rows = production["drivehub"]
            if not isinstance(rows, list) or len(rows) > 5000:
                raise ValueError()
            for item in rows:
                if (not isinstance(item, dict) or set(item) != _DRIVEHUB_OBSERVED
                        or not _id(item["source_id"]) or type(item["id"]) is not int or item["id"] < 1
                        or not _hash(item["sha256"]) or item["status"] not in ("active", "inactive")
                        or not all(_text(item[k]) for k in ("access_evidence", "recovery_evidence"))
                        or item["source_id"] in modules or item["id"] in module_ids):
                    raise ValueError()
                modules[item["source_id"]] = item
                module_ids.add(item["id"])
    except (ValueError, KeyError, TypeError, RecursionError):
        raise ClientError("Approvazione, revisione o inventario di promozione non coerenti.") from None
    if m["source_id"] in pages or m["slug"] in slugs:
        raise ClientError("Pagina di produzione già presente; revisione manuale richiesta.")
    references = set(m["links"]) - {m["source_id"]}
    if m["parent"] is not None:
        references.add(m["parent"])
    if any(key not in pages or pages[key]["status"] != "publish" for key in references):
        raise ClientError("Riferimenti di pagina non risolti in produzione.")
    mappings = []
    for item in m["media"]:
        found = media.get(item["source_id"])
        if found is None or found["sha256"] != item["sha256"]:
            raise ClientError("Media di produzione assente o con hash differente.")
        mappings.append({"source_id": item["source_id"], "staging_id": item["staging_id"],
                         "production_id": found["id"], "production_url": found["url"]})
    result = {"action": "create_draft", "manifest_sha256": fingerprint, "target": m["production_target"],
              "revision": m["revision"], "source_id": m["source_id"],
              "parent_id": pages[m["parent"]]["id"] if m["parent"] else None,
              "links": {key: pages[key]["id"] for key in sorted(references)},
              "media": mappings, "production_snapshot_sha256": digest(production)}
    if "title" in m:
        result["title"] = m["title"]
    if "featured_media" in m:
        featured = m["featured_media"]
        result["featured_media_id"] = media[featured]["id"] if featured else 0
    if "drivehub" in m:
        resolved = []
        for item in m["drivehub"]:
            observed = modules.get(item["source_id"])
            if (not observed or observed["id"] != item["production_id"] or observed["status"] != "active"
                    or any(observed[k] != item[k] for k in ("sha256", "access_evidence", "recovery_evidence"))):
                raise ClientError("Mapping DriveHub di produzione assente o non coerente.")
            resolved.append({"source_id": item["source_id"], "staging_id": item["staging_id"],
                             "production_id": item["production_id"]})
        result["drivehub"] = resolved
    return dict(result, plan_sha256=digest(result))

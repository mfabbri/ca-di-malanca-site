"""Offline WordPress attachment metadata contract for T04."""
from hashlib import sha256
import json
import re
from urllib.parse import urlsplit

from .client import ClientError

_FIELDS = ("source_id", "sha256", "mime", "alt", "caption", "rights", "source")


def media_description(media):
    """Bind the editorial identity to a marker without exposing the source URI."""
    if (not isinstance(media, dict)
            or any(not isinstance(media.get(k), str) or len(media[k]) > 2000
                   or any(c in media[k] for c in "\r\n\x00") for k in _FIELDS)
            or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", media["source_id"])
            or not re.fullmatch(r"[0-9a-f]{64}", media["sha256"])):
        raise ClientError("Identità media non valida.")
    raw = json.dumps({k: media[k] for k in _FIELDS}, sort_keys=True,
                     ensure_ascii=True, separators=(",", ":")).encode("ascii")
    marker = "CDM1-" + media["source_id"] + "-" + sha256(raw).hexdigest()
    return marker + " " + media["rights"]


def attachment_snapshot(records, expected, *, origin):
    """Convert authenticated context=edit REST records using explicit expected metadata.

    The marker binds expected metadata; it does not verify remote file bytes.
    Unrelated attachments are ignored. Conflicting or duplicate managed records fail.
    """
    try:
        base = urlsplit(origin)
        if (base.scheme != "https" or not base.hostname or base.username is not None
                or base.password is not None or base.port not in (None, 443)
                or base.path not in ("", "/") or base.query or base.fragment
                or not isinstance(records, list) or len(records) > 5000
                or not isinstance(expected, list) or len(expected) > 5000):
            raise ValueError()
        by_id = {}
        for media in expected:
            media_description(media)
            if media["source_id"] in by_id:
                raise ValueError()
            by_id[media["source_id"]] = media
        result, ids, sources = [], set(), set()
        for record in records:
            if not isinstance(record, dict):
                raise ValueError()
            description = record.get("description")
            raw = description.get("raw") if isinstance(description, dict) else None
            if not isinstance(raw, str):
                raise ValueError()
            if not raw.startswith("CDM1-"):
                continue
            match = re.match(r"CDM1-([a-z0-9][a-z0-9._-]{0,79})-([0-9a-f]{64}) ", raw)
            if not match:
                raise ValueError()
            source = match.group(1)
            if source not in by_id:
                continue
            media = by_id[source]
            caption = record.get("caption")
            url = record.get("source_url")
            parts = urlsplit(url)
            attachment_id = record.get("id")
            if (raw != media_description(media) or not isinstance(caption, dict)
                    or caption.get("raw") != media["caption"]
                    or record.get("alt_text") != media["alt"]
                    or record.get("mime_type") != media["mime"]
                    or type(attachment_id) is not int or attachment_id < 1
                    or attachment_id in ids or source in sources
                    or parts.scheme != "https" or parts.hostname != base.hostname
                    or parts.port not in (None, 443) or parts.username is not None
                    or parts.password is not None or parts.query or parts.fragment
                    or len(url) > 2048 or any(c.isspace() for c in url)):
                raise ValueError()
            ids.add(attachment_id)
            sources.add(source)
            result.append(dict({k: media[k] for k in _FIELDS}, id=attachment_id, url=url))
        return {"media": sorted(result, key=lambda row: row["id"])}
    except (ValueError, TypeError, KeyError, AttributeError):
        raise ClientError("Metadati REST media ambigui o incoerenti.") from None

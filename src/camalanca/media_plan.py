"""Piano media locale basato su identità e stato espliciti."""
from pathlib import Path
import hashlib
import json
import re

from .client import ClientError, read_json, unique_object
from .media import check_media

_FIELDS = {"id", "source_id", "sha256", "mime", "alt", "caption", "rights", "source"}


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=True,
                                     separators=(",", ":")).encode("ascii")).hexdigest()


def _snapshot(path):
    try:
        data = read_json(path, 2_000_000)
        if not isinstance(data, dict) or set(data) != {"media"} or not isinstance(data["media"], list):
            raise ValueError()
        entries = data["media"]
        if len(entries) > 5000:
            raise ValueError()
        for entry in entries:
            if not isinstance(entry, dict) or set(entry) != _FIELDS:
                raise ValueError()
            if type(entry["id"]) is not int or not 1 <= entry["id"] <= 2**63 - 1:
                raise ValueError()
            if not isinstance(entry["source_id"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", entry["source_id"]):
                raise ValueError()
            if not isinstance(entry["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]):
                raise ValueError()
            if entry["mime"] not in ("image/jpeg", "image/png", "image/webp", "application/pdf"):
                raise ValueError()
            if any(not isinstance(entry[k], str) or len(entry[k]) > 2000 for k in ("alt", "caption", "rights", "source")):
                raise ValueError()
        if len({x["id"] for x in entries}) != len(entries) or len({x["source_id"] for x in entries}) != len(entries):
            raise ValueError()
        return sorted(entries, key=lambda x: x["id"])
    except (OSError, ValueError, TypeError, RecursionError):
        raise ClientError("Istantanea media non valida o ambigua.") from None


def plan_media(manifest: Path, snapshot: Path):
    try:
        with manifest.open("rb") as stream:
            before = stream.read(256 * 1024 + 1)
        if len(before) > 256 * 1024:
            raise ValueError()
        checked = check_media(manifest)
        with manifest.open("rb") as stream:
            after = stream.read(256 * 1024 + 1)
        if before != after:
            raise ValueError()
        source = json.loads(before.decode("utf-8"), object_pairs_hook=unique_object)["media"]
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        raise ClientError("Manifest media non valido o modificato durante la lettura.") from None
    if len(source) != len(checked):
        raise ClientError("Manifest media modificato durante la lettura.")
    entries = _snapshot(snapshot)
    by_source = {item["source_id"]: item for item in entries}
    result = []
    for input_item, item in zip(source, checked):
        if input_item["source_id"] != item["source_id"]:
            raise ClientError("Manifest media modificato durante la lettura.")
        proposed = {key: input_item[key] for key in ("source_id", "alt", "caption", "rights", "source")}
        proposed.update({key: item[key] for key in ("mime", "sha256", "bytes")})
        current = by_source.get(item["source_id"])
        if current:
            if any(current[key] != proposed[key] for key in _FIELDS - {"id"}):
                raise ClientError("Media già associato con contenuto o metadati differenti.")
            action, attachment_id = "reuse", current["id"]
        else:
            action, attachment_id = "create", None
        result.append({"action": action, "attachment_id": attachment_id, "file": input_item["file"], "media": proposed})
    return {"snapshot_sha256": _digest(entries), "items": result, "plan_sha256": _digest(result)}

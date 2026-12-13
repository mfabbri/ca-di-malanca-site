"""Preflight locale per un lotto di media editoriali."""
from hashlib import sha256
from pathlib import Path, PureWindowsPath
import re
import stat

from .client import ClientError, read_json


_MIB = 1024 * 1024
_MAX_FILE = 20 * _MIB
_MAX_BATCH = 100 * _MIB
_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".pdf": "application/pdf",
}


def _signature(data):
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp"
    if data.startswith(b"%PDF-"):
        return "application/pdf"
    return None


def _asset(root, name):
    if (not isinstance(name, str) or re.search(r'[\\:\x00-\x1f]', name)
            or any(part in {"", ".", ".."} or part.endswith((" ", "."))
                   or PureWindowsPath(part).is_reserved() for part in name.split("/"))):
        raise ClientError("Percorso relativo del media non valido.")
    candidate = root.joinpath(*name.split("/"))
    mime = _TYPES.get(candidate.suffix.lower())
    if mime is None:
        raise ClientError("Estensione media non supportata.")
    asset = candidate.resolve(strict=True)
    if not asset.is_relative_to(root) or not stat.S_ISREG(asset.stat().st_mode):
        raise ClientError("Media fuori dalla cartella del manifest o non regolare.")
    return asset, mime


def _inspect(asset, mime, remaining):
    digest = sha256()
    size = 0
    with asset.open("rb") as stream:
        chunk = stream.read(64 * 1024)
        if _signature(chunk) != mime:
            raise ClientError("Firma del media incompatibile con l’estensione.")
        while chunk:
            size += len(chunk)
            if size > _MAX_FILE:
                raise ClientError("Il media supera 20 MiB.")
            if size > remaining:
                raise ClientError("Il lotto supera 100 MiB.")
            digest.update(chunk)
            chunk = stream.read(64 * 1024)
    return size, digest.hexdigest()


def _metadata(entry):
    keys = {"source_id", "file", "alt", "caption", "rights", "source"}
    if not isinstance(entry, dict) or set(entry) != keys:
        raise ClientError("Campi del media mancanti o non riconosciuti.")
    source_id = entry["source_id"]
    if not isinstance(source_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", source_id):
        raise ClientError("source_id del media non valido.")
    for field in ("alt", "caption", "rights", "source"):
        value = entry[field]
        if not isinstance(value, str) or len(value) > 2000 or "\x00" in value:
            raise ClientError(f"Campo {field} non valido.")
        if field in {"rights", "source"} and not value.strip():
            raise ClientError(f"Campo {field} obbligatorio.")
    return source_id


def check_media(manifest: Path):
    try:
        manifest = manifest.resolve(strict=True)
        if not stat.S_ISREG(manifest.stat().st_mode):
            raise ValueError()
        data = read_json(manifest, 256 * 1024)
        if not isinstance(data, dict) or set(data) != {"media"}:
            raise ValueError()
        entries = data["media"]
        if not isinstance(entries, list) or not 1 <= len(entries) <= 100:
            raise ValueError()
    except (OSError, ValueError, RuntimeError):
        raise ClientError("Manifest media non valido o illeggibile.") from None

    ids = set()
    first_by_digest = {}
    items = []
    remaining = _MAX_BATCH
    for index, entry in enumerate(entries, start=1):
        try:
            source_id = _metadata(entry)
            if source_id in ids:
                raise ClientError("source_id duplicato nel lotto.")
            asset, mime = _asset(manifest.parent, entry["file"])
            if mime.startswith("image/") and not entry["alt"].strip():
                raise ClientError("Alt obbligatorio per le foto editoriali.")
            size, digest = _inspect(asset, mime, remaining)
        except ClientError as error:
            raise ClientError(f"Media {index}: {error}") from None
        except (OSError, ValueError, RuntimeError):
            raise ClientError(f"Media {index}: file non leggibile.") from None
        ids.add(source_id)
        remaining -= size
        first_id = first_by_digest.setdefault(digest, source_id)
        items.append({
            "source_id": source_id,
            "mime": mime,
            "bytes": size,
            "sha256": digest,
            "duplicate_of": first_id if first_id != source_id else None,
        })
    return items

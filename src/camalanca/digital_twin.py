"""Offline checks for a supplied, self-contained GLB and review evidence."""
from hashlib import sha256
import json
import math
from pathlib import Path
import struct

from .client import ClientError, unique_object


def check_twin(path: Path, evidence):
    try:
        if (not isinstance(evidence, dict) or set(evidence) != {
                "sha256", "measured_cm", "tolerance_cm", "scale_reference", "rights_reference", "max_bytes", "performance_reference"}):
            raise ValueError()
        dimensions = evidence["measured_cm"]
        tolerance = evidence["tolerance_cm"]
        if (not isinstance(dimensions, list) or len(dimensions) != 2
                or any(type(x) not in (int, float) or not math.isfinite(x) or x <= 0 for x in dimensions)
                or type(tolerance) not in (int, float) or not math.isfinite(tolerance) or tolerance < 0
                or any(abs(actual - expected) > tolerance for actual, expected in zip(dimensions, (224, 137)))
                or type(evidence["max_bytes"]) is not int or evidence["max_bytes"] < 12
                or not all(isinstance(evidence[k], str) and evidence[k].strip() for k in
                           ("scale_reference", "rights_reference", "performance_reference"))):
            raise ValueError()
        size = path.stat().st_size
        if not path.is_file() or size > evidence["max_bytes"]:
            raise ValueError()
        digest = sha256()
        with path.open("rb") as stream:
            header = stream.read(12)
            magic, version, length = struct.unpack("<4sII", header)
            if magic != b"glTF" or version != 2 or length != size:
                raise ValueError()
            digest.update(header)
            document = None
            json_seen = False
            binary_seen = False
            while stream.tell() < size:
                chunk_header = stream.read(8)
                chunk_size, chunk_type = struct.unpack("<II", chunk_header)
                if chunk_size % 4 or chunk_size > size - stream.tell():
                    raise ValueError()
                digest.update(chunk_header)
                if not json_seen:
                    if chunk_type != 0x4E4F534A or chunk_size > 16_000_000:
                        raise ValueError()
                    chunk = stream.read(chunk_size)
                    digest.update(chunk)
                    document = json.loads(chunk.decode("utf-8"), object_pairs_hook=unique_object)
                    json_seen = True
                else:
                    if chunk_type != 0x004E4942 or binary_seen:
                        raise ValueError()
                    binary_seen = True
                    remaining = chunk_size
                    while remaining:
                        chunk = stream.read(min(remaining, 1024 * 1024))
                        if not chunk:
                            raise ValueError()
                        digest.update(chunk)
                        remaining -= len(chunk)
            if (not isinstance(document, dict) or document.get("asset", {}).get("version") != "2.0"
                    or not isinstance(document.get("meshes"), list) or not document["meshes"]
                    or any("uri" in item for group in ("buffers", "images") for item in document.get(group, []))
                    or digest.hexdigest() != evidence["sha256"]):
                raise ValueError()
        return {"container": "checked", "sha256": digest.hexdigest(), "bytes": size,
                "scale": "supplied_measurement_consistent", "rights": "reference_supplied",
                "performance": "size_budget_checked", "visual_validation": "required"}
    except (OSError, ValueError, TypeError, KeyError, AttributeError, struct.error, RecursionError, OverflowError):
        raise ClientError("Modello o evidenze di scala, diritti e prestazioni non validi.") from None

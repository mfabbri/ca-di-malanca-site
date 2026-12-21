"""Offline evidence checks for a private DriveHub replacement."""
from hashlib import sha256
import re


def permission_state(permissions, allowed_users):
    """Assess a complete supplied permission list against approved user IDs."""
    if not isinstance(permissions, list) or not permissions or not isinstance(allowed_users, set):
        return "unknown"
    if any(not isinstance(p, dict) for p in permissions):
        return "unknown"
    if any(p.get("type") == "anyone" for p in permissions):
        return "public_link"
    if any(p.get("type") != "user" or not p.get("id") or p["id"] not in allowed_users
           or p.get("role") not in {"owner", "reader", "writer", "commenter"}
           for p in permissions):
        return "unapproved"
    return "restricted"


def verify_file_bytes(content, expected_sha256):
    """Compare actual supplied bytes with a pinned digest."""
    if (not isinstance(content, bytes) or not isinstance(expected_sha256, str)
            or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256)):
        raise ValueError("Byte o hash non validi.")
    return sha256(content).hexdigest() == expected_sha256


def render_state(evidence, *, file_id, module_id, revision):
    """Require matching authenticated cold and warm observations."""
    if (not isinstance(evidence, list) or not isinstance(file_id, str) or not file_id
            or type(module_id) is not int or module_id < 1
            or not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{64}", revision)):
        raise ValueError("Evidenze non valide.")
    observations = {}
    for row in evidence:
        if (not isinstance(row, dict) or row.get("file_id") != file_id
                or row.get("module_id") != module_id or row.get("revision") != revision
                or row.get("cache") not in {"cold", "warm"} or row["cache"] in observations
                or type(row.get("visible")) is not bool or type(row.get("authenticated")) is not bool):
            raise ValueError("Evidenza di rendering ambigua.")
        observations[row["cache"]] = row["visible"] and row["authenticated"]
    if not all(observations.values()):
        return "failed"
    return "verified" if set(observations) == {"cold", "warm"} else "incomplete"


def replacement_readiness(*, permissions, allowed_users, bytes_match, rendering,
                          revision_matches, backup_verified):
    """Summarize supplied checks without granting write authorization."""
    checks = {
        "permissions": permission_state(permissions, allowed_users) == "restricted",
        "bytes": bytes_match is True,
        "rendering": rendering == "verified",
        "revision": revision_matches is True,
        "backup": backup_verified is True,
    }
    return {"state": "ready_for_review" if all(checks.values()) else "blocked",
            "checks": checks, "write_authorized": False}

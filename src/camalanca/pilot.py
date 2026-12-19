"""Offline review evidence check for the pilot exhibition."""
import re

from .client import ClientError
from .release import release_manifest


def pilot_readiness(manifest, review):
    """Check supplied review references without granting publication approval."""
    release = release_manifest(manifest)
    m = release["manifest"]
    try:
        if (not isinstance(review, dict)
                or set(review) != {"source_id", "revision", "manifest_sha256", "reviews"}
                or review["source_id"] != m["source_id"] or review["revision"] != m["revision"]
                or review["manifest_sha256"] != release["manifest_sha256"]
                or not isinstance(review["reviews"], dict)
                or set(review["reviews"]) != {"texts", "sources", "media_rights", "mobile"}):
            raise ValueError()
        for item in review["reviews"].values():
            if (not isinstance(item, dict) or set(item) != {"reviewer", "evidence"}
                    or not all(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", value)
                               for value in item.values())):
                raise ValueError()
    except (ValueError, KeyError, TypeError):
        raise ClientError("Revisioni del pilota mancanti o non coerenti con il manifest.") from None
    return {"source_id": m["source_id"], "revision": m["revision"],
            "manifest_sha256": release["manifest_sha256"], "review_references": "consistent",
            "publication": "requires_separate_approval"}

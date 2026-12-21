"""Offline review evidence check for the pilot exhibition."""
import re

from .client import ClientError
from .release import release_manifest


def pilot_readiness(manifest, review, *, require_mobile=False):
    """Check supplied review references without granting publication approval."""
    release = release_manifest(manifest)
    m = release["manifest"]
    try:
        if (not isinstance(review, dict)
                or not {"source_id", "revision", "manifest_sha256", "reviews"} <= set(review)
                or set(review) - {"source_id", "revision", "manifest_sha256", "reviews",
                                  "media_reviews", "mobile_checks", "drivehub_reviews"}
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
        media_reviews = review.get("media_reviews", {})
        if not isinstance(media_reviews, dict) or set(media_reviews) != {item["source_id"] for item in m["media"]}:
            raise ValueError()
        for media in m["media"]:
            item = media_reviews[media["source_id"]]
            if (not isinstance(item, dict) or set(item) != {"sha256", "reviewer", "evidence"}
                    or item["sha256"] != media["sha256"]
                    or not all(isinstance(item[k], str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", item[k])
                               for k in ("reviewer", "evidence"))):
                raise ValueError()
        module_reviews = review.get("drivehub_reviews", {})
        modules = m.get("drivehub", [])
        if not isinstance(module_reviews, dict) or set(module_reviews) != {item["source_id"] for item in modules}:
            raise ValueError()
        for module in modules:
            item = module_reviews[module["source_id"]]
            if (not isinstance(item, dict) or set(item) != {"sha256", "reviewer", "evidence"}
                    or item["sha256"] != module["sha256"]
                    or not all(isinstance(item[k], str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", item[k])
                               for k in ("reviewer", "evidence"))):
                raise ValueError()
        if "mobile_checks" in review:
            checks = review["mobile_checks"]
            if not isinstance(checks, list) or not 1 <= len(checks) <= 10:
                raise ValueError()
            widths = set()
            for check in checks:
                if (not isinstance(check, dict) or set(check) != {"width", "overflow", "navigation", "media", "evidence"}
                        or type(check["width"]) is not int or not 1 <= check["width"] <= 768
                        or check["width"] in widths
                        or any(check[key] != "pass" for key in ("overflow", "navigation", "media"))
                        or not isinstance(check["evidence"], str)
                        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", check["evidence"])):
                    raise ValueError()
                widths.add(check["width"])
        elif require_mobile:
            raise ValueError()
    except (ValueError, KeyError, TypeError):
        raise ClientError("Revisioni del pilota mancanti o non coerenti con il manifest.") from None
    result = {"source_id": m["source_id"], "revision": m["revision"],
            "manifest_sha256": release["manifest_sha256"], "review_references": "consistent",
            "publication": "requires_separate_approval"}
    if "mobile_checks" in review:
        result["mobile_widths_reviewed"] = sorted(widths)
    if "drivehub" in m:
        result["drivehub_reviews_count"] = len(modules)
    return result

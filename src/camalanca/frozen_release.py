"""Freeze and recheck a T07 promotion package without network access."""
from copy import deepcopy
from hmac import compare_digest
import re

from .client import ClientError
from .references import rewrite_release
from .release import digest

_FIELDS = ("manifest", "staging", "production", "approval", "content", "links")


def freeze_release(bundle):
    """Validate supplied evidence and return a portable, hash-bound package.

    The package includes content and must be kept in private storage.
    Its digest is not a signature or an authorization.
    """
    if not isinstance(bundle, dict) or set(bundle) != set(_FIELDS):
        raise ClientError("Pacchetto di rilascio non valido.")
    rendered = rewrite_release(*(bundle[key] for key in _FIELDS))
    payload = {"version": 1, "bundle": deepcopy(bundle),
               "plan_sha256": rendered["plan_sha256"],
               "rendered_sha256": rendered["content_sha256"]}
    return dict(payload, sha256=digest(payload))


def check_frozen_release(package, expected_sha256, staging, production):
    """Verify a pinned package against separately supplied current observations."""
    if (not isinstance(package, dict)
            or set(package) != {"version", "bundle", "plan_sha256", "rendered_sha256", "sha256"}
            or type(package["version"]) is not int or package["version"] != 1
            or not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256)
            or not isinstance(package["sha256"], str)
            or not re.fullmatch(r"[0-9a-f]{64}", package["sha256"])):
        raise ClientError("Pacchetto congelato o hash atteso non valido.")
    rebuilt = freeze_release(package["bundle"])
    if package != rebuilt or not compare_digest(rebuilt["sha256"], expected_sha256):
        raise ClientError("Integrità del pacchetto congelato non verificata.")
    bundle = rebuilt["bundle"]
    # Validate current inventories with the same strict ID checks used when
    # freezing. Python equality alone treats 12, 12.0 and True as equal.
    rewrite_release(bundle["manifest"], staging, production, bundle["approval"],
                    bundle["content"], bundle["links"])
    if (digest(staging) != digest(bundle["staging"])
            or digest(production) != digest(bundle["production"])):
        raise ClientError("Revisioni o inventario diversi dal pacchetto congelato.")
    return {"state": "consistent", "sha256": rebuilt["sha256"],
            "plan_sha256": rebuilt["plan_sha256"], "rendered_sha256": rebuilt["rendered_sha256"],
            "write_authorized": False}

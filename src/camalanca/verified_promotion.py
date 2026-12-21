"""Connect frozen release checks to an injected production channel."""
from copy import deepcopy

from .client import ClientError
from .frozen_release import check_frozen_release
from .pilot import pilot_readiness
from .promotion_apply import execute_promotion, reconcile_intent
from .references import rewrite_release
from .release import plan_promotion


def execute_verified_promotion(package, expected_sha256, *, channel, observe_staging,
                               observe_evidence, pilot_review,
                               journal, actor, authorize, verify_contract):
    """Create one draft through an independently verified conditional contract.

    All observers, authority checks and transport are supplied by the caller.
    No credentials or live transport are loaded here.
    """
    package = deepcopy(package)
    try:
        bundle = package["bundle"]
        manifest = bundle["manifest"]
        if not isinstance(manifest.get("title"), str) or not manifest["title"].strip():
            raise ClientError("Titolo approvato richiesto per la bozza.")
        if channel.target != manifest["production_target"]:
            raise ClientError("Canale produzione differente dal manifest.")
        pilot_readiness(manifest, pilot_review, require_mobile=True)
        if verify_contract(channel.target, channel.account_id) is not True:
            raise ClientError("Contratto condizionale non verificato.")
        channel.verify()
        stage = observe_staging()
        identities, media_evidence, drivehub = observe_evidence()
        current = channel.inventory(identities, media_evidence, drivehub=drivehub)
        check_frozen_release(package, expected_sha256, stage, current)
    except (KeyError, TypeError, AttributeError):
        raise ClientError("Pacchetto o canale di promozione non valido.") from None

    attempt = None

    def observe():
        nonlocal attempt
        fresh_stage = observe_staging()
        draft = channel.lookup_draft(attempt) if attempt is not None else None
        identities, media_evidence, drivehub = observe_evidence()
        mapping = deepcopy(identities)
        if draft is not None:
            mapping["sources"].append({"id": draft["id"], "source_id": manifest["source_id"]})
        fresh = channel.inventory(mapping, media_evidence, drivehub=drivehub)
        return fresh_stage, fresh, draft

    def create(payload):
        nonlocal attempt
        attempt = deepcopy(payload)
        return channel.create_draft(payload, verify_contract=verify_contract)

    return execute_promotion(manifest, bundle["staging"], bundle["production"], bundle["approval"],
                             bundle["content"], bundle["links"], journal=journal, actor=actor,
                             observe=observe, authorize=authorize, create_draft=create)


def reconcile_verified_promotion(package, expected_sha256, operation, *, channel, observe_staging,
                                 observe_evidence, journal, verify_contract):
    """Resolve a recorded intent with reads only. Never retry a creation."""
    bundle = deepcopy(package)["bundle"]
    check_frozen_release(package, expected_sha256, bundle["staging"], bundle["production"])
    manifest = bundle["manifest"]
    if (channel.target != manifest["production_target"] or "title" not in manifest
            or verify_contract(channel.target, channel.account_id) is not True):
        raise ClientError("Canale di riconciliazione non verificato.")
    channel.verify()
    args = tuple(bundle[k] for k in ("manifest", "staging", "production", "approval", "content", "links"))
    plan = plan_promotion(*args[:4])
    rendered = rewrite_release(*args)
    payload = {"target": channel.target, "source_id": manifest["source_id"], "slug": manifest["slug"],
               "status": "draft", "parent": plan["parent_id"] or 0, "title": manifest["title"],
               "content": rendered["content"], "operation": operation,
               "expected_snapshot_sha256": plan["production_snapshot_sha256"]}
    if "featured_media_id" in plan:
        payload["featured_media"] = plan["featured_media_id"]

    def observe():
        stage = observe_staging()
        draft = channel.lookup_draft(payload)
        identities, media_evidence, drivehub = observe_evidence()
        mapping = deepcopy(identities)
        if draft is not None:
            mapping["sources"].append({"id": draft["id"], "source_id": manifest["source_id"]})
        return stage, channel.inventory(mapping, media_evidence, drivehub=drivehub), draft

    return reconcile_intent(journal, operation, *args, observe=observe)

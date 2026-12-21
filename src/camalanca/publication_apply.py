"""Revision-bound publication with an injected transport. No network client."""
from copy import deepcopy
import re
from datetime import datetime
from uuid import uuid4

from .client import ClientError, read_json
from .draft_journal import _locked, _time
from .media_apply import _persist
from .references import publication_check
from .release import digest


def reconcile_publication(manifest, staging, baseline, promotion_approval, content, links,
                          approved_draft, approval, current, observed):
    """Classify a publication using a fresh inventory and page observation."""
    gate = publication_check(manifest, staging, baseline, promotion_approval, content,
                             links, approved_draft, approval)
    try:
        if (not isinstance(observed, dict) or set(observed) != set(approved_draft)
                or observed["status"] not in ("draft", "publish")
                or any(observed[k] != approved_draft[k] for k in approved_draft if k != "status")
                or type(observed["id"]) is not int):
            raise ValueError()
        if (not isinstance(current, dict) or set(current) != set(baseline)
                or current["target"] != gate["target"] or not isinstance(current["pages"], list)):
            raise ValueError()
        expected = {"source_id": manifest["source_id"],
                    "id": gate["id"], "slug": manifest["slug"], "status": observed["status"]}
        if current["pages"].count(expected) != 1:
            raise ValueError()
        remaining = list(current["pages"])
        remaining.remove(expected)
        if digest(dict(current, pages=remaining)) != digest(baseline):
            raise ValueError()
    except (ValueError, KeyError, TypeError, RecursionError):
        raise ClientError("Pubblicazione non riconciliabile con la revisione approvata.") from None
    return dict(gate, state="published" if observed["status"] == "publish" else "not_applied")


def _fingerprint(gate, approval):
    return digest({"gate": gate, "approval": approval})


def _load(path, target):
    if not path.exists():
        return {"version": 1, "target": target, "records": []}
    try:
        data = read_json(path, 5_000_000)
        if (not isinstance(data, dict) or set(data) != {"version", "target", "records"}
                or data["version"] != 1 or data["target"] != target
                or not isinstance(data["records"], list) or len(data["records"]) > 10000):
            raise ValueError()
        operations, states = set(), {}
        for row in data["records"]:
            if (not isinstance(row, dict) or set(row) != {"operation", "fingerprint", "id", "state", "timestamp"}
                    or not isinstance(row["operation"], str) or not re.fullmatch(r"[0-9a-f]{32}", row["operation"])
                    or not isinstance(row["fingerprint"], str) or not re.fullmatch(r"[0-9a-f]{64}", row["fingerprint"])
                    or row["operation"] in operations
                    or type(row["id"]) is not int or row["id"] < 1
                    or (row["id"] in states and states[row["id"]] != "not_applied")
                    or row["state"] not in ("pending", "ambiguous", "published", "not_applied")
                    or not isinstance(row["timestamp"], str)):
                raise ValueError()
            if datetime.fromisoformat(row["timestamp"]).tzinfo is None:
                raise ValueError()
            operations.add(row["operation"])
            states[row["id"]] = row["state"]
        return data
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        raise ClientError("Journal pubblicazione non valido.") from None


def publication_journal_status(journal, target):
    """Return redacted counts from an existing private publication journal."""
    from pathlib import Path
    from .client import checked_url

    path = Path(journal)
    if (path.is_symlink() or not path.is_file()
            or path.resolve().is_relative_to(Path(__file__).resolve().parents[2])):
        raise ClientError("Journal privato non disponibile.")
    data = _load(path, checked_url(target))
    counts = {state: 0 for state in ("pending", "ambiguous", "published", "not_applied")}
    for record in data["records"]:
        counts[record["state"]] += 1
    return {"counts": counts, "requires_reconciliation": counts["pending"] + counts["ambiguous"]}


def execute_publication(manifest, staging, baseline, promotion_approval, content, links,
                        approved_draft, approval, *, journal, observe, authorize, publish):
    """Publish only after fresh checks and independent caller authorization.

    observe() returns (staging, inventory, page). authorize(gate, approval) must
    independently verify consent, actor, target and recoverable backup.
    publish(gate) must use a conditional revision-bound write or fail closed.
    """
    gate = publication_check(manifest, staging, baseline, promotion_approval, content,
                             links, approved_draft, approval)
    fingerprint = _fingerprint(gate, approval)
    with _locked(journal) as path:
        data = _load(path, gate["target"])
        if len(data["records"]) >= 10000 or any(r["id"] == gate["id"] and r["state"] != "not_applied"
                                                for r in data["records"]):
            raise ClientError("Pubblicazione già registrata o da riconciliare.")
        fresh, inventory, page = observe()
        if fresh != staging:
            raise ClientError("Revisione staging modificata.")
        state = reconcile_publication(manifest, staging, baseline, promotion_approval, content, links,
                                      approved_draft, approval, inventory, page)
        if state["state"] != "not_applied" or authorize(deepcopy(gate), deepcopy(approval)) is not True:
            raise ClientError("Consenso o bozza non verificati.")
        operation = uuid4().hex
        # A previous not-applied record is retained as a distinct attempt.
        record = {"operation": operation, "fingerprint": fingerprint, "id": gate["id"],
                  "state": "pending", "timestamp": _time()}
        data["records"].append(record)
        _persist(path, data)
        try:
            publish(deepcopy(gate))
            fresh, inventory, page = observe()
            if fresh != staging:
                raise ClientError("Revisione staging modificata.")
            result = reconcile_publication(manifest, staging, baseline, promotion_approval, content, links,
                                           approved_draft, approval, inventory, page)
            if result["state"] != "published":
                raise ClientError("Pubblicazione non verificata.")
            record.update(state="published", timestamp=_time())
            _persist(path, data)
            return {"state": "published", "operation": operation}
        except Exception:
            record.update(state="ambiguous", timestamp=_time())
            _persist(path, data)
            raise ClientError("Esito pubblicazione incerto; riconciliare prima di riprovare.") from None


def reconcile_publication_intent(manifest, staging, baseline, promotion_approval, content, links,
                                 approved_draft, approval, *, journal, operation, observe):
    """Resolve a recorded attempt using observations only."""
    gate = publication_check(manifest, staging, baseline, promotion_approval, content,
                             links, approved_draft, approval)
    with _locked(journal) as path:
        data = _load(path, gate["target"])
        record = next((r for r in data["records"] if r["operation"] == operation), None)
        if (record is None or record["id"] != gate["id"] or record["fingerprint"] != _fingerprint(gate, approval)
                or record["state"] not in ("pending", "ambiguous")):
            raise ClientError("Intento pubblicazione non riconosciuto.")
        fresh, inventory, page = observe()
        if fresh != staging:
            raise ClientError("Revisione staging modificata.")
        result = reconcile_publication(manifest, staging, baseline, promotion_approval, content, links,
                                       approved_draft, approval, inventory, page)
        record.update(state=result["state"], timestamp=_time())
        _persist(path, data)
        return {"state": result["state"], "operation": operation}


def rehearse_publication(bundle, *, lost_response=False):
    """Exercise publication against an in-memory simulation only."""
    from tempfile import TemporaryDirectory
    from pathlib import Path

    fields = ("manifest", "staging", "production", "promotion_approval", "content", "links",
              "draft", "publication_approval")
    if not isinstance(bundle, dict) or set(bundle) != set(fields):
        raise ClientError("Pacchetto di prova pubblicazione non valido.")
    manifest, staging, baseline, promotion, content, links, draft, approval = (bundle[k] for k in fields)
    publication_check(manifest, staging, baseline, promotion, content, links, draft, approval)
    page = deepcopy(draft)
    inventory = deepcopy(baseline)
    row = {"source_id": manifest["source_id"], "id": draft["id"], "slug": manifest["slug"], "status": "draft"}
    inventory["pages"].append(row)

    def observe():
        return deepcopy((staging, inventory, page))

    def publish(gate):
        page["status"] = row["status"] = "publish"
        if lost_response:
            raise OSError("simulated")

    args = (manifest, staging, baseline, promotion, content, links, draft, approval)
    with TemporaryDirectory() as directory:
        journal = Path(directory) / "publication.json"
        try:
            result = execute_publication(*args, journal=journal, observe=observe,
                                         authorize=lambda gate, consent: True, publish=publish)
        except ClientError:
            if not lost_response or not journal.exists():
                raise
            record = _load(journal, approval["target"])["records"][-1]
            result = reconcile_publication_intent(*args, journal=journal,
                                                   operation=record["operation"], observe=observe)
        return {"mode": "simulation", "state": result["state"], "live_writes": 0}


def rehearse_release(bundle, *, lost_promotion=False, lost_publication=False, pilot_review=None):
    """Exercise both gates against one in-memory inventory. No live transport."""
    from hashlib import sha256
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from .promotion_apply import execute_promotion, reconcile_intent, _journal

    fields = {"manifest", "staging", "production", "promotion_approval", "content", "links",
              "draft", "publication_approval"}
    if not isinstance(bundle, dict) or set(bundle) != fields:
        raise ClientError("Pacchetto di prova rilascio non valido.")
    manifest, staging, baseline, approval, content, links, expected, publication = (
        bundle[k] for k in ("manifest", "staging", "production", "promotion_approval", "content",
                            "links", "draft", "publication_approval"))
    publication_check(manifest, staging, baseline, approval, content, links, expected, publication)
    pilot = None
    if pilot_review is not None:
        from .pilot import pilot_readiness
        pilot = pilot_readiness(manifest, pilot_review, require_mobile=True)
    inventory, page = deepcopy(baseline), None
    next_id = max([row["id"] for group in ("pages", "media") for row in inventory[group]] + [0]) + 1
    args = (manifest, staging, baseline, approval, content, links)

    def observe():
        return deepcopy((staging, inventory, page))

    def create(payload):
        nonlocal page
        page = {"target": payload["target"], "source_id": payload["source_id"], "id": next_id,
                "status": "draft", "revision": "simulated-1", "parent_id": payload["parent"],
                "content_sha256": sha256(payload["content"].encode()).hexdigest()}
        if "featured_media" in payload:
            page["featured_media_id"] = payload["featured_media"]
        if "title" in payload:
            page["title"] = payload["title"]
        inventory["pages"].append({"source_id": payload["source_id"], "id": next_id,
                                   "slug": payload["slug"], "status": "draft"})
        if lost_promotion:
            raise OSError("simulated")

    def publish(gate):
        page["status"] = inventory["pages"][-1]["status"] = "publish"
        if lost_publication:
            raise OSError("simulated")

    with TemporaryDirectory() as directory:
        promotion_journal = Path(directory) / "promotion.json"
        publication_journal = Path(directory) / "publication.json"
        try:
            promoted = execute_promotion(*args, journal=promotion_journal, actor="simulation",
                                         authorize=lambda plan, approval, actor: True,
                                         observe=observe, create_draft=create)
        except ClientError:
            if not lost_promotion or not promotion_journal.exists():
                raise
            record = _journal(promotion_journal, baseline["target"])["records"][-1]
            promoted = reconcile_intent(promotion_journal, record["operation"], *args, observe=observe)
        # The supplied review must match the actual simulated creation in every field.
        if promoted["state"] != "recovered" or page != expected:
            raise ClientError("Bozza simulata diversa dalla revisione fornita.")
        pub_args = (*args, expected, publication)
        try:
            result = execute_publication(*pub_args, journal=publication_journal, observe=observe,
                                         authorize=lambda gate, consent: True, publish=publish)
        except ClientError:
            if not lost_publication or not publication_journal.exists():
                raise
            record = _load(publication_journal, baseline["target"])["records"][-1]
            result = reconcile_publication_intent(*pub_args, journal=publication_journal,
                                                  operation=record["operation"], observe=observe)
        result = {"mode": "simulation", "promotion": promoted["state"],
                  "publication": result["state"], "live_writes": 0}
        if pilot is not None:
            result["pilot"] = pilot
        return result

"""T07 draft-only promotion executor. Transport and authority are supplied by the caller."""
from .client import ClientError, checked_url, read_json
from .draft_journal import _locked, _time
from .media_apply import _persist
from .references import reconcile_promotion, rewrite_release
from .release import digest, plan_promotion
from copy import deepcopy
import re
from datetime import datetime
from pathlib import Path
from uuid import uuid4


def _journal(path, target):
    if not path.exists():
        return {"version": 1, "target": target, "records": []}
    try:
        data = read_json(path, 5_000_000)
        if (set(data) != {"version", "target", "records"} or data["version"] != 1
                or data["target"] != target or not isinstance(data["records"], list)
                or len(data["records"]) > 10000):
            raise ValueError()
        operations, pending, mappings = set(), set(), {}
        for record in data["records"]:
            if (not isinstance(record, dict)
                    or set(record) != {"operation", "source_id", "plan_sha256", "actor", "state", "timestamp", "draft_id"}
                    or not re.fullmatch(r"[0-9a-f]{32}", record["operation"])
                    or record["operation"] in operations
                    or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", record["source_id"])
                    or not re.fullmatch(r"[0-9a-f]{64}", record["plan_sha256"])
                    or not re.fullmatch(r"[A-Za-z0-9._-]{1,128}", record["actor"])
                    or record["state"] not in ("pending", "ambiguous", "recovered", "not_applied")
                    or not isinstance(record["timestamp"], str)):
                raise ValueError()
            stamp = datetime.fromisoformat(record["timestamp"])
            if stamp.tzinfo is None:
                raise ValueError()
            operations.add(record["operation"])
            source = record["source_id"]
            if source in pending or source in mappings:
                raise ValueError()
            if record["state"] in ("pending", "ambiguous"):
                if source in pending or source in mappings or record["draft_id"] is not None:
                    raise ValueError()
                pending.add(source)
            elif record["state"] == "recovered":
                page = record["draft_id"]
                if type(page) is not int or page < 1 or source in mappings or page in mappings.values():
                    raise ValueError()
                mappings[source] = page
            elif record["draft_id"] is not None:
                raise ValueError()
        return data
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        raise ClientError("Journal promozioni non valido o target differente.") from None


def _prepared(manifest, staging, baseline, approval, content, links):
    plan = plan_promotion(manifest, staging, baseline, approval)
    rendered = rewrite_release(manifest, staging, baseline, approval, content, links)
    return plan, rendered


def _check_parent(candidate, plan):
    if candidate is not None and (not isinstance(candidate, dict)
            or type(candidate.get("parent_id")) is not int
            or candidate["parent_id"] != (plan["parent_id"] or 0)):
        raise ClientError("Genitore della bozza non verificato.")


def execute_promotion(manifest, staging, baseline, approval, content, links, *,
                      journal, actor, observe, authorize, create_draft):
    """Create one draft through an injected transport after fresh observation.

    observe() returns (staging, production_inventory, draft_or_none).
    create_draft(payload) must only create a draft. The caller must independently
    authenticate the actor, approval and target and authorize the transport.
    authorize(plan, approval, actor) must independently verify consent, backup,
    target and transport, and return True before an intent is recorded.
    """
    if not isinstance(actor, str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,128}", actor):
        raise ClientError("Attore non valido.")
    plan, rendered = _prepared(manifest, staging, baseline, approval, content, links)
    target, source = plan["target"], plan["source_id"]
    fingerprint = digest({"plan": plan, "content_sha256": rendered["content_sha256"]})
    with _locked(journal) as path:
        data = _journal(path, target)
        if len(data["records"]) >= 10000:
            raise ClientError("Limite journal promozioni raggiunto.")
        if any(r["source_id"] == source and r["state"] != "not_applied" for r in data["records"]):
            raise ClientError("Promozione già presente o da riconciliare.")
        fresh_staging, current, draft = observe()
        if fresh_staging != staging:
            raise ClientError("Revisione staging modificata.")
        state = reconcile_promotion(manifest, staging, baseline, current, approval, content, links, draft)
        if state["state"] != "not_applied":
            raise ClientError("Bozza già presente.")
        if authorize(deepcopy(plan), deepcopy(approval), actor) is not True:
            raise ClientError("Consenso alla promozione non verificato.")
        operation = uuid4().hex
        record = {"operation": operation, "source_id": source, "plan_sha256": fingerprint,
                  "actor": actor, "state": "pending", "timestamp": _time(), "draft_id": None}
        data["records"].append(record)
        _persist(path, data)
        payload = {"target": target, "source_id": source, "slug": manifest["slug"],
                   "status": "draft", "parent": plan["parent_id"] or 0, "content": rendered["content"],
                   "operation": operation, "expected_snapshot_sha256": plan["production_snapshot_sha256"]}
        if "title" in plan:
            payload["title"] = plan["title"]
        if "featured_media_id" in plan:
            payload["featured_media"] = plan["featured_media_id"]
        try:
            create_draft(payload)
            after_staging, after, candidate = observe()
            if after_staging != staging:
                raise ClientError("Revisione staging modificata.")
            _check_parent(candidate, plan)
            result = reconcile_promotion(manifest, staging, baseline, after, approval, content, links, candidate)
            if result["state"] != "recovered":
                raise ClientError("Creazione non verificata.")
            if any(r["draft_id"] == result["draft_id"] for r in data["records"]):
                raise ClientError("ID bozza già associato.")
            record.update(state="recovered", draft_id=result["draft_id"], timestamp=_time())
            _persist(path, data)
            return dict(result, operation=operation)
        except Exception:
            record.update(state="ambiguous", draft_id=None, timestamp=_time())
            _persist(path, data)
            raise ClientError("Esito promozione incerto; riconciliare prima di riprovare.") from None


def reconcile_intent(journal, operation, manifest, staging, baseline, approval, content, links, *, observe):
    """Resolve an interrupted operation from fresh observations without writing WordPress."""
    plan, rendered = _prepared(manifest, staging, baseline, approval, content, links)
    fingerprint = digest({"plan": plan, "content_sha256": rendered["content_sha256"]})
    with _locked(journal) as path:
        data = _journal(path, plan["target"])
        record = next((r for r in data["records"] if r["operation"] == operation), None)
        if (record is None or record["source_id"] != plan["source_id"]
                or record["plan_sha256"] != fingerprint or record["state"] not in ("pending", "ambiguous")):
            raise ClientError("Intento di promozione non riconosciuto.")
        fresh, current, draft = observe()
        if fresh != staging:
            raise ClientError("Revisione staging modificata.")
        _check_parent(draft, plan)
        result = reconcile_promotion(manifest, staging, baseline, current, approval, content, links, draft)
        if result["draft_id"] is not None and any(r["draft_id"] == result["draft_id"] for r in data["records"]):
            raise ClientError("ID bozza già associato.")
        record.update(state=result["state"], draft_id=result["draft_id"], timestamp=_time())
        _persist(path, data)
        return result


def journal_status(journal, target):
    """Read a private journal and return counts without identities or content."""
    path = Path(journal)
    if (path.is_symlink() or not path.is_file()
            or path.resolve().is_relative_to(Path(__file__).resolve().parents[2])):
        raise ClientError("Journal privato non disponibile.")
    data = _journal(path, checked_url(target))
    counts = {state: 0 for state in ("pending", "ambiguous", "recovered", "not_applied")}
    for record in data["records"]:
        counts[record["state"]] += 1
    return {"counts": counts, "requires_reconciliation": counts["pending"] + counts["ambiguous"]}


def rehearse_promotion(bundle, *, lost_response=False):
    """Run the executor against an in-memory WordPress simulation."""
    from copy import deepcopy
    from tempfile import TemporaryDirectory
    from hashlib import sha256

    fields = {"manifest", "staging", "production", "approval", "content", "links"}
    if not isinstance(bundle, dict) or set(bundle) != fields:
        raise ClientError("Pacchetto di prova non valido.")
    manifest, staging, baseline, approval, content, links = (
        bundle[key] for key in ("manifest", "staging", "production", "approval", "content", "links"))
    plan, _ = _prepared(manifest, staging, baseline, approval, content, links)
    current, draft = deepcopy(baseline), None
    next_id = max([row["id"] for group in ("pages", "media") for row in current[group]] + [0]) + 1

    def observe():
        return deepcopy((staging, current, draft))

    def create(payload):
        nonlocal draft
        draft = {"target": payload["target"], "source_id": payload["source_id"], "id": next_id,
                 "status": "draft", "revision": "simulated-1", "parent_id": payload["parent"],
                 "content_sha256": sha256(payload["content"].encode("utf-8")).hexdigest()}
        if "featured_media" in payload:
            draft["featured_media_id"] = payload["featured_media"]
        if "title" in payload:
            draft["title"] = payload["title"]
        current["pages"].append({"source_id": payload["source_id"], "id": next_id,
                                 "slug": payload["slug"], "status": "draft"})
        if lost_response:
            raise OSError("simulated")

    args = (manifest, staging, baseline, approval, content, links)
    with TemporaryDirectory() as directory:
        journal = Path(directory) / "journal.json"
        try:
            result = execute_promotion(*args, journal=journal, actor="simulation",
                                       authorize=lambda plan, approval, actor: True,
                                       observe=observe, create_draft=create)
        except ClientError:
            if not lost_response or not journal.exists():
                raise
            data = _journal(journal, plan["target"])
            operation = data["records"][-1]["operation"]
            result = reconcile_intent(journal, operation, *args, observe=observe)
        return {"mode": "simulation", "state": result["state"],
                "journal": journal_status(journal, plan["target"]), "live_writes": 0}

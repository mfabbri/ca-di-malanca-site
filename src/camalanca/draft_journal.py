"""Private, target-scoped draft intent journal. No WordPress writes."""
from contextlib import contextmanager
from datetime import datetime, timezone
import os
from pathlib import Path
import re
from uuid import uuid4

from .client import ClientError, checked_url, read_json
from .draft import _digest, reconcile_draft
from .media_apply import _check_storage, _persist


@contextmanager
def _locked(path):
    path = Path(path)
    repo = Path(__file__).resolve().parents[2]
    if path.is_symlink() or path.resolve().is_relative_to(repo) or not path.parent.is_dir():
        raise ClientError("Journal bozze fuori dall’area privata.")
    lock = path.with_name(path.name + ".lock")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except OSError:
        raise ClientError("Journal bozze occupato o non persistibile.") from None
    try:
        _check_storage(path)
        yield path
    finally:
        os.close(fd)
        lock.unlink(missing_ok=True)


def _load(path, target):
    try:
        if not path.exists():
            return {"version": 1, "target": target, "mappings": {}, "audit": []}
        data = read_json(path, 5_000_000)
        if (not isinstance(data, dict) or set(data) != {"version", "target", "mappings", "audit"}
                or data["version"] != 1 or data["target"] != target
                or not isinstance(data["mappings"], dict) or not isinstance(data["audit"], list)
                or len(data["mappings"]) > 5000 or len(data["audit"]) > 10000):
            raise ValueError()
        ids = set()
        for source, page in data["mappings"].items():
            if (not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", source) or type(page) is not int
                    or not 1 <= page <= 2**63 - 1 or page in ids):
                raise ValueError()
            ids.add(page)
        operations = set()
        unresolved = set()
        for item in data["audit"]:
            if (not isinstance(item, dict) or set(item) != {"operation", "source_id", "plan_sha256", "actor", "state", "timestamp"}
                    or not re.fullmatch(r"[0-9a-f]{32}", item["operation"]) or item["operation"] in operations
                    or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", item["source_id"])
                    or not re.fullmatch(r"[0-9a-f]{64}", item["plan_sha256"])
                    or not re.fullmatch(r"[A-Za-z0-9._-]{1,128}", item["actor"])
                    or item["state"] not in ("pending", "ambiguous", "recovered", "not_applied")
                    or not isinstance(item["timestamp"], str)):
                raise ValueError()
            operations.add(item["operation"])
            source = item["source_id"]
            if item["state"] in ("pending", "ambiguous"):
                if source in unresolved:
                    raise ValueError()
                unresolved.add(source)
            if item["state"] == "recovered" and source not in data["mappings"]:
                raise ValueError()
        return data
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        raise ClientError("Journal bozze non valido o associato a un altro target.") from None


def _time():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def record_intent(path, target, plan, snapshot, actor):
    """Persist an intent before a future write. The caller owns authorization."""
    target = checked_url(target)
    if not isinstance(actor, str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,128}", actor):
        raise ClientError("Attore audit non valido.")
    observed = reconcile_draft(plan, snapshot)
    if observed["state"] != "not_applied":
        raise ClientError("Piano già applicato o non pronto per un nuovo intento.")
    source = plan["proposal"]["source_id"]
    with _locked(path) as journal_path:
        data = _load(journal_path, target)
        if len(data["audit"]) >= 10000 or len(data["mappings"]) >= 5000:
            raise ClientError("Limite journal bozze raggiunto.")
        if any(a["source_id"] == source and a["state"] in ("pending", "ambiguous") for a in data["audit"]):
            raise ClientError("Intento bozza irrisolto; riconciliare prima di riprovare.")
        mapped = data["mappings"].get(source)
        if mapped is not None and mapped != plan["page_id"]:
            raise ClientError("Mapping bozza in conflitto con il piano.")
        if plan["page_id"] is not None and any(
                key != source and value == plan["page_id"] for key, value in data["mappings"].items()):
            raise ClientError("ID bozza già associato a un'altra identità.")
        operation = uuid4().hex
        data["audit"].append({"operation": operation, "source_id": source, "plan_sha256": _digest(plan),
                              "actor": actor, "state": "pending", "timestamp": _time()})
        _persist(journal_path, data)
        return operation


def mark_ambiguous(path, target, operation, plan):
    target = checked_url(target)
    with _locked(path) as journal_path:
        data = _load(journal_path, target)
        record = next((a for a in data["audit"] if a["operation"] == operation), None)
        if (record is None or record["plan_sha256"] != _digest(plan)
                or record["state"] not in ("pending", "ambiguous")):
            raise ClientError("Intento bozza non riconosciuto.")
        record["state"] = "ambiguous"
        record["timestamp"] = _time()
        _persist(journal_path, data)


def reconcile_intent(path, target, operation, plan, snapshot):
    """Resolve a persisted intent from a fresh snapshot without a remote write."""
    target = checked_url(target)
    observed = reconcile_draft(plan, snapshot)
    with _locked(path) as journal_path:
        data = _load(journal_path, target)
        record = next((a for a in data["audit"] if a["operation"] == operation), None)
        source = plan["proposal"]["source_id"]
        if (record is None or record["source_id"] != source or record["plan_sha256"] != _digest(plan)
                or record["state"] not in ("pending", "ambiguous")):
            raise ClientError("Intento bozza assente, già risolto o modificato.")
        if observed["state"] == "recovered":
            page_id = observed["page_id"]
            if (data["mappings"].get(source, page_id) != page_id
                    or any(key != source and value == page_id for key, value in data["mappings"].items())):
                raise ClientError("Identità bozza in conflitto nel journal.")
            data["mappings"][source] = page_id
            record["state"] = "recovered"
        elif observed["state"] == "not_applied":
            record["state"] = "not_applied"
        else:
            raise ClientError("Esito bozza non riconciliabile.")
        record["timestamp"] = _time()
        _persist(journal_path, data)
        return record["state"]

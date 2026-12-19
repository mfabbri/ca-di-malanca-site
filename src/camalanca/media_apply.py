"""Guarded media-plan executor with injected upload transport and private ledger."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
from urllib.parse import urlsplit
from uuid import uuid4

from .client import ClientError, Target
from .media import _signature
from .media_plan import plan_media


_LIMIT = 5_000_000
_LEDGER_KEYS = {"version", "mappings", "audit"}
_IDENTITY = re.compile(r"[a-z0-9][a-z0-9._-]{0,79}\Z")
_MAPPING_FIELDS = ("source_id", "sha256", "mime", "alt", "caption", "rights", "source")


def _digest(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    return sha256(raw).hexdigest()


def _valid_url(value):
    if not isinstance(value, str) or len(value) > 2048:
        return False
    try:
        parts = urlsplit(value)
        return (parts.scheme == "https" and bool(parts.hostname) and parts.username is None
                and parts.password is None and parts.netloc.isascii()
                and not any(char.isspace() for char in value))
    except ValueError:
        return False


def _ledger(path):
    path = Path(path)
    try:
        if path.is_symlink():
            raise ValueError()
        if not path.exists():
            return {"version": 1, "mappings": [], "audit": []}
        info = path.stat()
        if not stat.S_ISREG(info.st_mode) or info.st_size > _LIMIT:
            raise ValueError()
        data = json.loads(path.read_text(encoding="utf-8"))
        if (not isinstance(data, dict) or data.get("version") not in (1, 2)
                or set(data) != (_LEDGER_KEYS | ({"target"} if data.get("version") == 2 else set()))
                or not isinstance(data.get("mappings"), list) or not isinstance(data.get("audit"), list)
                or len(data["mappings"]) > 5000 or len(data["audit"]) > 10000):
            raise ValueError()
        if data["version"] == 2 and (not isinstance(data["target"], dict)
                or set(data["target"]) != {"wordpress_url", "home_url"}
                or not all(_valid_url(value) for value in data["target"].values())):
            raise ValueError()
        owners, ids = set(), set()
        for item in data["mappings"]:
            if (not isinstance(item, dict) or set(item) != set(_MAPPING_FIELDS) | {"id", "url"}
                    or not isinstance(item.get("source_id"), str) or not _IDENTITY.fullmatch(item["source_id"])
                    or type(item.get("id")) is not int or item["id"] < 1
                    or not isinstance(item.get("sha256"), str) or not re.fullmatch(r"[0-9a-f]{64}", item["sha256"])
                    or not _valid_url(item.get("url"))
                    or any(not isinstance(item.get(field), str) or len(item[field]) > 2000
                           for field in ("mime", "alt", "caption", "rights", "source"))
                    or item["source_id"] in owners or item["id"] in ids):
                raise ValueError()
            owners.add(item["source_id"])
            ids.add(item["id"])
        operations, unresolved = set(), set()
        hashes = {item["source_id"]: item["sha256"] for item in data["mappings"]}
        for record in data["audit"]:
            if (not isinstance(record, dict)
                    or set(record) != {"operation_id", "source_id", "action", "state", "sha256", "timestamp"}
                    or not isinstance(record.get("operation_id"), str)
                    or not re.fullmatch(r"[0-9a-f]{32}", record["operation_id"])
                    or record["operation_id"] in operations
                    or not isinstance(record.get("source_id"), str) or not _IDENTITY.fullmatch(record["source_id"])
                    or record.get("action") not in ("create", "reuse")
                    or record.get("state") not in ("pending", "complete", "ambiguous", "reused", "mapped", "recovered")
                    or not isinstance(record.get("sha256"), str) or not re.fullmatch(r"[0-9a-f]{64}", record["sha256"])
                    or not isinstance(record.get("timestamp"), str)):
                raise ValueError()
            operations.add(record["operation_id"])
            source = record["source_id"]
            if record["state"] in ("pending", "ambiguous"):
                if source in unresolved or record["action"] != "create":
                    raise ValueError()
                unresolved.add(source)
            elif hashes.get(source) != record["sha256"]:
                raise ValueError()
        return data
    except (OSError, ValueError, TypeError, RecursionError, UnicodeError):
        raise ClientError("Mapping/audit media non validi o non leggibili; apply interrotto.") from None


def _persist(path, ledger):
    path = Path(path)
    try:
        if path.is_symlink() or not path.parent.is_dir():
            raise OSError()
        repo = Path(__file__).resolve().parents[2]
        if path.resolve(strict=False).is_relative_to(repo):
            raise OSError()
        raw = json.dumps(ledger, ensure_ascii=True, sort_keys=True, indent=2).encode("ascii") + b"\n"
        if len(raw) > _LIMIT:
            raise OSError()
        temp = path.with_name(path.name + ".tmp-" + uuid4().hex)
        fd = os.open(temp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp, path)
        finally:
            if temp.exists():
                temp.unlink()
    except (OSError, ValueError, TypeError, RecursionError):
        raise ClientError("Mapping/audit media non persistibili in area privata.") from None


def _check_storage(path):
    """Check atomic persistence before any upload, without touching the ledger."""
    probe = path.with_name(path.name + ".probe-" + uuid4().hex)
    replacement = probe.with_name(probe.name + ".replace")
    owned = None
    try:
        fd = os.open(probe, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        owned = probe
        with os.fdopen(fd, "wb") as stream:
            stream.write(b"camalanca-storage-probe")
            stream.flush()
            os.fsync(stream.fileno())
        # Reserve the destination so an existing file cannot be overwritten.
        reserve = os.open(replacement, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(reserve)
        try:
            os.replace(probe, replacement)
        except OSError:
            replacement.unlink(missing_ok=True)
            raise
        owned = replacement
        if replacement.read_bytes() != b"camalanca-storage-probe":
            raise OSError()
    except OSError:
        raise ClientError("Persistenza atomica del ledger non verificabile; nessuna richiesta inviata.") from None
    finally:
        if owned is not None:
            try:
                owned.unlink(missing_ok=True)
            except OSError:
                pass


def _timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _read_upload(manifest, item):
    try:
        root = Path(manifest).resolve(strict=True).parent
        asset = (root / item["file"]).resolve(strict=True)
        if not asset.is_relative_to(root) or not stat.S_ISREG(asset.stat().st_mode):
            raise ValueError()
        content = asset.read_bytes()
        media = item["media"]
        if (len(content) != media.get("bytes") or len(content) > 20 * 1024 * 1024
                or sha256(content).hexdigest() != media.get("sha256")
                or _signature(content[:64 * 1024]) != media.get("mime")):
            raise ValueError()
        return asset.name, content
    except (OSError, ValueError, KeyError, RuntimeError):
        raise ClientError("File media cambiato o non valido prima dell’upload; nessuna richiesta inviata.") from None


def apply_media_plan(plan, manifest: Path, snapshot: Path, ledger_path: Path, *, uploader):
    """Apply a verified plan through an explicit injected uploader.

    The caller must pass a protected ledger path outside the repository. No network
    transport is provided here. Ambiguous upload outcomes are journaled and never
    retried automatically; reconcile them against a fresh media snapshot first.
    """
    if not callable(uploader):
        raise ClientError("Trasporto upload esplicito richiesto; nessun upload implicito.")
    try:
        if not isinstance(plan, dict) or plan != plan_media(manifest, snapshot):
            raise ValueError()
        if plan.get("plan_sha256") != _digest(plan["items"]):
            raise ValueError()
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        raise ClientError("Piano media non valido, alterato o non più coerente con lo snapshot.") from None

    path = Path(ledger_path)
    try:
        repo = Path(__file__).resolve().parents[2]
        if (path.is_symlink() or path.resolve(strict=False).is_relative_to(repo)
                or not path.parent.is_dir()):
            raise OSError()
    except (OSError, RuntimeError):
        raise ClientError("Mapping/audit media non persistibili in area privata.") from None
    lock = path.with_name(path.name + ".lock")
    try:
        if lock.is_symlink():
            raise FileExistsError()
        lock_fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except OSError:
        raise ClientError("Mapping/audit media occupati o lock non persistibile; nessuna richiesta inviata.") from None

    try:
        ledger = _ledger(path)
        target = getattr(uploader, "target", None)
        if isinstance(target, Target):
            identity = {"wordpress_url": target.wordpress_url, "home_url": target.home_url}
            if ledger["version"] == 1:
                if ledger["mappings"] or ledger["audit"]:
                    raise ClientError("Ledger privo di identità ambiente; riconciliazione manuale richiesta.")
                ledger = dict(ledger, version=2, target=identity)
            elif ledger["target"] != identity:
                raise ClientError("Ledger associato a un target diverso; operazione interrotta.")
        elif ledger["version"] != 1:
            raise ClientError("Target del ledger non verificabile.")
        _check_storage(path)
        if len(ledger["audit"]) + len(plan["items"]) > 10000 or len(ledger["mappings"]) + len(plan["items"]) > 5000:
            raise ClientError("Limite mapping/audit raggiunto; apply interrotto.")
        mapping_by_source = {item["source_id"]: item for item in ledger["mappings"]}
        pending = {item["source_id"] for item in ledger["audit"] if item["state"] in ("pending", "ambiguous")}
        actions = {item["media"]["source_id"]: item["action"] for item in plan["items"]}
        if any(actions.get(source_id) != "reuse" for source_id in pending):
            raise ClientError("Esito upload precedente ambiguo; riconciliare uno snapshot prima di riprovare.")
        planned = {item["media"]["source_id"]: item for item in plan["items"]}
        for record in ledger["audit"]:
            if record["state"] in ("pending", "ambiguous"):
                item = planned[record["source_id"]]
                if record["sha256"] != item["media"]["sha256"]:
                    raise ClientError("Hash dell'intento precedente diverso dal media osservato; revisione necessaria.")
        owners = {item["id"]: item["source_id"] for item in ledger["mappings"]}
        for item in plan["items"]:
            media = item["media"]
            existing = mapping_by_source.get(media["source_id"])
            if existing and (any(existing[field] != media.get(field) for field in _MAPPING_FIELDS)
                             or (item["action"] == "reuse" and (existing["id"] != item["attachment_id"]
                                                              or existing["url"] != media.get("url")))):
                raise ClientError("Mapping persistente in conflitto con il piano media.")
            if item["action"] == "reuse":
                owner = owners.setdefault(item["attachment_id"], media["source_id"])
                if owner != media["source_id"]:
                    raise ClientError("ID media già associato a un'altra identità.")

        results = []
        for item in plan["items"]:
            media = item["media"]
            source_id = media["source_id"]
            existing = mapping_by_source.get(source_id)
            unresolved = [record for record in ledger["audit"]
                          if record["source_id"] == source_id and record["state"] in ("pending", "ambiguous")]
            if unresolved and item["action"] == "reuse":
                if existing is not None:
                    if (any(existing[field] != media.get(field) for field in _MAPPING_FIELDS)
                            or existing["id"] != item["attachment_id"]):
                        raise ClientError("Snapshot di riconciliazione in conflitto con il mapping persistente.")
                    result = existing
                else:
                    result = {field: media[field] for field in _MAPPING_FIELDS}
                    result.update(id=item["attachment_id"], url=media["url"])
                    ledger["mappings"].append(result)
                    mapping_by_source[source_id] = result
                for record in unresolved:
                    record["state"] = "recovered"
                    record["timestamp"] = _timestamp()
                _persist(path, ledger)
                state = "recovered"
            elif existing is not None:
                if any(existing[field] != media.get(field) for field in _MAPPING_FIELDS):
                    raise ClientError("Mapping persistente in conflitto con il piano media.")
                if item["action"] == "reuse" and existing["id"] != item["attachment_id"]:
                    raise ClientError("ID persistente diverso dallo snapshot; nuovo piano richiesto.")
                state = "reused" if item["action"] == "reuse" else "mapped"
                result = existing
            elif item["action"] == "reuse":
                result = {field: media[field] for field in _MAPPING_FIELDS}
                result.update(id=item["attachment_id"], url=media["url"])
                ledger["mappings"].append(result)
                mapping_by_source[source_id] = result
                state = "reused"
            else:
                filename, content = _read_upload(manifest, item)
                audit = {
                    "operation_id": uuid4().hex, "source_id": source_id, "action": "create",
                    "state": "pending", "sha256": media["sha256"], "timestamp": _timestamp(),
                }
                ledger["audit"].append(audit)
                _persist(path, ledger)
                try:
                    response = uploader(content, dict(media, filename=filename))
                    if (not isinstance(response, dict) or set(response) != {"id", "url"}
                            or type(response.get("id")) is not int or response["id"] < 1
                            or not _valid_url(response.get("url"))):
                        raise ValueError()
                    if any(mapped["id"] == response["id"] and mapped["source_id"] != source_id
                           for mapped in ledger["mappings"]):
                        raise ValueError()
                except Exception:
                    audit["state"] = "ambiguous"
                    _persist(path, ledger)
                    raise ClientError("Esito upload ambiguo; riconciliare lo snapshot prima di riprovare.") from None
                result = {field: media[field] for field in _MAPPING_FIELDS}
                result.update(id=response["id"], url=response["url"])
                ledger["mappings"].append(result)
                mapping_by_source[source_id] = result
                audit["state"] = "complete"
                ledger["audit"][-1]["timestamp"] = _timestamp()
                _persist(path, ledger)
                state = "created"

            if (item["action"] == "reuse" and state == "reused") or state == "mapped":
                ledger["audit"].append({
                    "operation_id": uuid4().hex, "source_id": source_id, "action": item["action"],
                    "state": state, "sha256": media["sha256"], "timestamp": _timestamp(),
                })
                _persist(path, ledger)
            results.append({"source_id": source_id, "state": state, "attachment_id": result["id"], "url": result["url"]})

        return {
            "state": "complete", "plan_sha256": plan["plan_sha256"], "items": results,
            "ledger_sha256": _digest(ledger),
        }
    finally:
        os.close(lock_fd)
        try:
            lock.unlink()
        except OSError:
            pass

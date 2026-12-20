"""Apply the identified editorial-note cleanup to the mapped staging association page."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import runpy
import sys
from urllib.parse import urlencode, urlsplit
from uuid import uuid4

from camalanca.editorial_notes import content_hash, remove_review_notes
from camalanca.staging import _verified_staging
from camalanca.staging_session import _unprotect_dpapi, load_staging_session


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply-authorized", action="store_true", required=True)
    parser.parse_args()
    index_path = Path(os.environ["CDM_SESSION_INDEX"]).resolve()
    repo = Path(__file__).resolve().parents[2]
    index = json.loads(index_path.read_text(encoding="utf-8-sig"))
    root = Path(index["association_review"]["mapping"]).resolve().parent
    if index_path.is_relative_to(repo) or root.is_relative_to(repo):
        raise ValueError("Custodia privata richiesta.")
    snapshot_path = max(root.glob("staging-media-audit-*.dpapi"), key=lambda p: p.stat().st_mtime)
    snapshot = json.loads(_unprotect_dpapi(snapshot_path.read_bytes()))
    site = index["target"]["expected_site_base"]
    if snapshot["target"].rstrip("/") != site.rstrip("/"):
        raise ValueError("Target snapshot diverso.")
    target, credentials = load_staging_session(index_path, site)
    client = _verified_staging(target, credentials, HTTPSConnection)
    protect = runpy.run_path(str(Path(__file__).with_name("staging-media-audit.py")))["protect"]
    audit_dir = root / ("editorial-cleanup-" + uuid4().hex)

    def save(name, value):
        raw = json.dumps(value, ensure_ascii=False).encode("utf-16-le")
        encrypted = protect(raw)
        if _unprotect_dpapi(encrypted).encode("utf-16-le") != raw:
            raise ValueError("Protezione non verificata.")
        path = audit_dir / (name + ".dpapi")
        with path.open("xb") as stream:
            stream.write(encrypted)
            stream.flush()
            os.fsync(stream.fileno())
        if path.read_bytes() != encrypted:
            raise ValueError("Rilettura audit non riuscita.")

    def read(page_id):
        return client._get(f"/wp/v2/pages/{page_id}", {
            "context": "edit", "_fields": "id,status,modified_gmt,content",
        }).body

    observed = {}
    for key in ("home", "association", "temporary_exhibition", "purocielo_history"):
        baseline = snapshot["pages"][key]
        page = read(baseline["id"])
        if (page["id"] != baseline["id"] or page["status"] != "private"
                or page["modified_gmt"] != baseline["modified_gmt"]
                or content_hash(page["content"]["raw"]) != content_hash(baseline["content"]["raw"])):
            raise ValueError("Revisione cambiata dopo la verifica.")
        observed[key] = page
    page = observed["association"]
    raw = page["content"]["raw"]
    candidate = remove_review_notes(raw, content_hash(raw))
    audit_dir.mkdir()
    save("backup", {"utc": datetime.now(timezone.utc).isoformat(), "target": site,
                    "page": page, "candidate": candidate, "snapshot": str(snapshot_path)})
    latest = read(page["id"])
    if (latest["status"] != "private" or latest["modified_gmt"] != page["modified_gmt"]
            or latest["content"]["raw"] != raw):
        save("conflict", {"event": "conflict_before_write"})
        raise ValueError("Conflitto prima della scrittura.")
    authorization = client.transport.authorization
    if not authorization:
        raise ValueError("Autorizzazione REST assente.")
    save("intent", {"utc": datetime.now(timezone.utc).isoformat(), "id": page["id"],
                    "before": content_hash(raw), "after": content_hash(candidate)})
    parts = urlsplit(target.wordpress_url)
    path = parts.path + "/?" + urlencode({"rest_route": f"/wp/v2/pages/{page['id']}", "context": "edit"})
    connection = HTTPSConnection(parts.hostname, parts.port or 443, timeout=30)
    try:
        connection.request("POST", path, body=json.dumps({"content": candidate}).encode("utf-8"),
                           headers={"Authorization": authorization, "Accept": "application/json",
                                    "Content-Type": "application/json"})
        response = connection.getresponse()
        status = response.status
        response.read(2_000_001)
        save("response", {"status": status})
    except Exception as error:
        save("uncertain", {"error_type": type(error).__name__})
    finally:
        connection.close()
    # Never repeat a write after an uncertain response.
    after = read(page["id"])
    if after["id"] != page["id"] or after["status"] != "private" or after["content"]["raw"] != candidate:
        save("verification_failed", {"observed_sha256": content_hash(after["content"]["raw"])})
        raise ValueError("Esito da riconciliare.")
    save("verified", {"utc": datetime.now(timezone.utc).isoformat(), "id": page["id"],
                      "sha256": content_hash(candidate), "modified_gmt": after["modified_gmt"]})
    print("Correzione staging verificata. Stato privato conservato.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Operazione interrotta: " + type(error).__name__, file=sys.stderr)
        raise SystemExit(1) from None

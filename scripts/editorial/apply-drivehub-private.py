"""Apply the approved private-photo plan to staging with an encrypted journal."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import re
import runpy
from urllib.parse import urlencode, urlsplit
from uuid import uuid4

from camalanca.drivehub_html_plan import html_placement_plan
from camalanca.staging import _verified_staging
from camalanca.staging_session import _unprotect_dpapi, load_staging_session


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--expected-site", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--apply-authorized", action="store_true")
    mode.add_argument("--plan-only", action="store_true")
    parser.add_argument("--accept-unverified-bytes", action="store_true", required=True)
    args = parser.parse_args()
    index_path = Path(os.environ["CDM_SESSION_INDEX"]).resolve()
    folder = Path(os.environ["CDM_PRIVATE_MEDIA_FOLDER"]).resolve()
    root = folder.parent
    repo = Path(__file__).resolve().parents[2]
    if root.is_relative_to(repo) or index_path.is_relative_to(repo):
        raise ValueError("private storage required")

    def read(path):
        return json.loads(_unprotect_dpapi(path.read_bytes()))

    def one(pattern):
        paths = list(folder.glob(pattern))
        if len(paths) != 1:
            raise ValueError("ambiguous reference")
        return paths[0]

    report = read(one("review-*.dpapi"))
    pages = report["offline_editorial_plan"]["pages"]
    checks = next(r["files"] for r in reversed(report["rest_read_checks"]) if "files" in r)
    mappings = {r["sha256_expected"]: r for r in checks}
    cleanup = Path(os.environ["CDM_PRIVATE_EDITORIAL_CLEANUP"]).resolve()
    if not cleanup.is_relative_to(root):
        raise ValueError("private storage required")
    snapshot_ref = next(read(p) for p in cleanup.glob("*.dpapi") if "candidate" in read(p))
    snapshot = read(Path(snapshot_ref["snapshot"]))
    if snapshot["target"].rstrip("/") != args.expected_site.rstrip("/"):
        raise ValueError("target mismatch")
    target, credentials = load_staging_session(index_path, args.expected_site)
    client = _verified_staging(target, credentials, HTTPSConnection)
    transport = client.transport

    def get(route, params=None):
        response = transport._request(target.rest_url + route, route, params or {},
                                      target.timeout_seconds, transport.authorization)
        if response.status != 200:
            raise ValueError("read failed")
        return response.body

    cap = get("/wp/v2/users/me", {"context": "edit", "_fields": "capabilities"})["capabilities"]
    if cap.get("edit_pages") is not True:
        raise ValueError("capability")
    verified = read(one("drive-verification-*.dpapi"))
    candidates, backups = {}, {}
    for key, plan in pages.items():
        page_id = plan["page_id"]
        if type(page_id) is not int or page_id < 1:
            raise ValueError("page identity")
        page = get(f"/wp/v2/pages/{page_id}", {"context": "edit"})
        raw = page["content"]["raw"]
        if (page["id"] != page_id or page["status"] != "private"
                or sha256(raw.encode()).hexdigest() != plan["revision_sha256"]):
            raise ValueError("revision conflict")
        placements = []
        for item in plan["placements"]:
            placement = dict(item)
            if item["action"] == "replace":
                mapping = mappings[item["sha256"]]
                fid, mid = mapping["file_id"], mapping["module_id"]
                if not re.fullmatch(r"[A-Za-z0-9_-]+", fid) or type(mid) is not int or mid < 1:
                    raise ValueError("module identity")
                module = get(f"/drivehub/v1/modules/{mid}")
                config = module.get("config") or {}
                folders = config.get("folders", [])
                if (str(module.get("id")) != str(mid) or module.get("status") != "active"
                        or config.get("requireLogin") is not True
                        or config.get("allowedRoles") != ["administrator"]
                        or config.get("allFolders") is not False or len(folders) != 1
                        or folders[0].get("id") != fid):
                    raise ValueError("module conflict")
                permissions = get(f"/drivehub/v1/files/{fid}/permissions",
                                  {"account_id": verified["account_id"]}).get("permissions")
                if (not isinstance(permissions, list) or not permissions
                        or any(p.get("type") != "user" for p in permissions)):
                    raise ValueError("file permissions")
                placement["module_id"] = mid
            placements.append(placement)
        candidate = html_placement_plan(raw, plan["revision_sha256"], placements)
        backups[key] = {"id": page_id, "status": page["status"], "raw": raw,
                        "modified_gmt": page["modified_gmt"]}
        if candidate["content"] != raw:
            candidates[key] = candidate["content"]

    if args.plan_only:
        print(json.dumps({"pages_checked": len(backups), "pages_to_update": len(candidates),
                          "remote_writes": 0}))
        return
    protect = runpy.run_path(str(Path(__file__).with_name("staging-media-audit.py")))["protect"]
    journal = folder / ("approved-replacement-" + uuid4().hex)
    journal.mkdir()

    def record(event, **details):
        payload = json.dumps({"utc": datetime.now(timezone.utc).isoformat(),
                              "event": event, **details}, ensure_ascii=False).encode("utf-16-le")
        encrypted = protect(payload)
        if _unprotect_dpapi(encrypted).encode("utf-16-le") != payload:
            raise ValueError("journal protection")
        path = journal / (uuid4().hex + ".dpapi")
        with path.open("xb") as stream:
            stream.write(encrypted)
            stream.flush()
            os.fsync(stream.fileno())
        if path.read_bytes() != encrypted:
            raise ValueError("journal verification")

    record("backup", pages=backups, byte_verification="waived_by_operator",
           restore="Restore only the affected private page raw after checking current revision.")
    parts = urlsplit(target.wordpress_url)
    for key, content in candidates.items():
        backup = backups[key]
        route = f"/wp/v2/pages/{backup['id']}"
        fresh = get(route, {"context": "edit"})
        if (fresh["status"] != "private" or fresh["content"]["raw"] != backup["raw"]
                or fresh["modified_gmt"] != backup["modified_gmt"]):
            raise ValueError("revision conflict")
        record("intent", key=key, after_sha256=sha256(content.encode()).hexdigest())
        connection = HTTPSConnection(parts.hostname, parts.port or 443, timeout=30)
        try:
            connection.request("POST", parts.path + "/?" + urlencode({"rest_route": route}),
                               body=json.dumps({"content": content}).encode(),
                               headers={"Authorization": transport.authorization,
                                        "Content-Type": "application/json", "Accept": "application/json"})
            response = connection.getresponse()
            status = response.status
            response.read(2_000_001)
        except Exception as error:
            record("uncertain", key=key, error=type(error).__name__)
            raise
        finally:
            connection.close()
        record("response", key=key, status=status)
        if status != 200:
            raise ValueError("write rejected")
        after = get(route, {"context": "edit"})
        if after["status"] != "private" or after["content"]["raw"] != content:
            record("verification_failed", key=key)
            raise ValueError("verification failed")
        record("verified", key=key, sha256=sha256(content.encode()).hexdigest())
    record("complete", updated=len(candidates))
    print(json.dumps({"updated": len(candidates), "private_audit": "verified"}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Operazione interrotta. Verificare il journal privato prima di riprovare.",
              type(error).__name__)
        raise SystemExit(1) from None

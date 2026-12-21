"""Read-only, scoped staging verification. Inputs stay in the private register."""
import json
from hashlib import sha256
import os
from pathlib import Path
import re
from http.client import HTTPSConnection

from camalanca.staging import _verified_staging
from camalanca.client import ClientError
from camalanca.staging_session import _unprotect_dpapi, load_staging_session
from camalanca.drivehub_readiness import permission_state
from camalanca.drivehub_replacement import digest


def main():
    index_path = Path(os.environ["CDM_SESSION_INDEX"]).resolve()
    repo = Path(__file__).resolve().parents[2]
    if index_path.is_relative_to(repo):
        raise ValueError("private index required")
    index = json.loads(index_path.read_text(encoding="utf-8-sig"))
    if index["target"]["environment"] != "staging":
        raise ValueError("staging required")
    expected = os.environ.get("CDM_VERIFIED_STAGING_BASE")
    if not expected or expected != index["target"]["expected_site_base"]:
        raise ValueError("independent target validation failed")
    target, credentials = load_staging_session(index_path, expected)
    root = Path(index["association_review"]["mapping"]).resolve().parent
    if root.is_relative_to(repo):
        raise ValueError("private register required")
    def one(parent, pattern):
        files = list(parent.glob(pattern))
        if len(files) != 1:
            raise ValueError("ambiguous reference")
        return files[0]
    def read(path):
        return json.loads(_unprotect_dpapi(path.read_bytes()))
    folder = one(root, "media-binary-backup-*")
    review = read(one(folder, "review-*.dpapi"))
    approval = read(one(folder, "operator-review-*.dpapi"))
    verified = read(one(folder, "drive-verification-*.dpapi"))
    prep = one(folder, "drivehub-upload-prep-*")
    prepared = read(prep / "mapping.dpapi")["files"]
    cleanup = one(root, "*cleanup*")
    refs = [read(f) for f in cleanup.glob("*.dpapi")]
    snapshot_ref = [r for r in refs if "candidate" in r]
    if len(snapshot_ref) != 1:
        raise ValueError("ambiguous snapshot")
    snapshot = read(Path(snapshot_ref[0]["snapshot"]))
    plans = review["offline_editorial_plan"]["pages"]
    keys = {"home", "association", "temporary_exhibition", "purocielo_history"}
    if set(plans) != keys or set(approval["pages"]) != keys or set(snapshot["pages"]) != keys:
        raise ValueError("page scope")
    hashes = {p["sha256"] for plan in plans.values() for p in plan["placements"]
              if p["action"] == "replace"}
    if len(hashes) != 5 or not hashes <= {r["sha256"] for r in approval["image_scope"]}:
        raise ValueError("image scope")
    client = _verified_staging(target, credentials, HTTPSConnection)
    transport = client.transport
    def get(route, params=None):
        result = transport._request(target.rest_url + route, route, params or {},
                                    target.timeout_seconds, transport.authorization)
        if result.status != 200 or not isinstance(result.body, dict):
            raise ValueError("read failed")
        return result.body
    for key in sorted(keys):
        row = approval["pages"][key]
        page = get("/wp/v2/pages/" + str(row["id"]), {"context": "edit", "_fields": "id,status,content"})
        if (page["id"] != row["id"] or page["status"] != "private"
                or digest(page["content"]["raw"]) != row["sha256"]
                or snapshot["pages"][key]["id"] != row["id"]):
            raise ValueError("page conflict")
    listing = get("/drivehub/v1/files", {"folder_id": verified["folder_id"],
                  "account_id": verified["account_id"], "page_size": 100})
    if listing.get("nextPageToken"):
        raise ValueError("incomplete listing")
    results = []
    for h in sorted(hashes):
        matches = [r for r in verified["files"] if r["expected_sha256"] == h and r["size_matches"]]
        if len(matches) != 1:
            raise ValueError("file mapping")
        row = matches[0]
        local = [r for r in prepared if r["sha256"] == h]
        if len(local) != 1 or Path(local[0]["file"]).name != local[0]["file"]:
            raise ValueError("file mapping")
        local_path = prep / local[0]["file"]
        if sha256(local_path.read_bytes()).hexdigest() != h:
            raise ValueError("file mapping")
        fid = row["id"]
        if not isinstance(fid, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", fid):
            raise ValueError("file identity")
        remote = [r for r in listing.get("files", []) if r.get("id") == fid]
        perms = get("/drivehub/v1/files/" + fid + "/permissions",
                    {"account_id": verified["account_id"]}).get("permissions")
        prior = row.get("permissions")
        allowed = {p["id"] for p in prior if p.get("type") == "user" and p.get("id")}
        results.append({"metadata_matches": len(remote) == 1 and
                        remote[0].get("name") == row["name"] and
                        str(remote[0].get("size")) == str(local_path.stat().st_size) and
                        remote[0].get("mimeType") == row["mime"],
                        "permissions_restricted": permission_state(perms, allowed) == "restricted"})
    print(json.dumps({"pages_verified": len(keys), "files_checked": len(results),
                      "metadata_matches": sum(r["metadata_matches"] for r in results),
                      "permissions_restricted": sum(r["permissions_restricted"] for r in results),
                      "module_verification": "not_performed", "content_writes": 0}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        known = {"page scope", "image scope", "page conflict", "file mapping", "file identity",
                 "incomplete listing", "read failed", "ambiguous reference", "ambiguous snapshot",
                 "private index required", "staging required", "private register required",
                 "independent target validation failed"}
        print(json.dumps({"state": "stopped", "error_type": type(error).__name__,
                          "detail": str(error) if isinstance(error, ClientError) or str(error) in known else None,
                          "content_writes": 0}))
        raise SystemExit(1) from None

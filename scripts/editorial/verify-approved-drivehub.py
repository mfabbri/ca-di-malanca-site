"""Verify approved staging revisions and existing DriveHub mappings using GET."""
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import re
import runpy
from uuid import uuid4

from camalanca.drivehub_readiness import permission_state
from camalanca.staging import _verified_staging
from camalanca.staging_session import _unprotect_dpapi, load_staging_session


def main():
    index_path = Path(os.environ["CDM_SESSION_INDEX"]).resolve()
    index = json.loads(index_path.read_text(encoding="utf-8-sig"))
    expected = os.environ.get("CDM_VERIFIED_STAGING_BASE")
    root = Path(index["association_review"]["mapping"]).resolve().parent
    repo = Path(__file__).resolve().parents[2]
    if (not expected or expected != index["target"]["expected_site_base"]
            or root.is_relative_to(repo) or index_path.is_relative_to(repo)):
        raise ValueError("target")
    def one(parent, pattern):
        files = list(parent.glob(pattern))
        if len(files) != 1:
            raise ValueError("ambiguous reference")
        return files[0]
    def read(path):
        return json.loads(_unprotect_dpapi(path.read_bytes()))
    folder = one(root, "media-binary-backup-*")
    approval = read(one(folder, "operator-review-*.dpapi"))
    diagnosis = read(one(folder, "revision-diagnosis-*.dpapi"))
    comparison = read(one(folder, "editorial-comparison-*.dpapi"))
    review = read(one(folder, "review-*.dpapi"))
    verified = read(one(folder, "drive-verification-*.dpapi"))
    protect = runpy.run_path(str(Path(__file__).with_name("staging-media-audit.py")))["protect"]
    def record(event, **details):
        data = json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),
                               event=event, **details), ensure_ascii=False).encode("utf-16-le")
        blob = protect(data)
        if _unprotect_dpapi(blob).encode("utf-16-le") != data:
            raise ValueError("audit protection")
        path = folder / ("approved-drivehub-" + uuid4().hex + ".dpapi")
        with path.open("xb") as stream:
            stream.write(blob)
            stream.flush()
            os.fsync(stream.fileno())
        if path.read_bytes() != blob:
            raise ValueError("audit verification")
    target, credentials = load_staging_session(index_path, expected)
    transport = _verified_staging(target, credentials, HTTPSConnection).transport
    def get(route, params=None):
        response = transport._request(target.rest_url + route, route, params or {},
                                      target.timeout_seconds, transport.authorization)
        if response.status != 200 or not isinstance(response.body, dict):
            raise ValueError("read failed")
        return response.body
    pages = {}
    for key in ("home", "association"):
        pid = approval["pages"][key]["id"]
        if type(pid) is not int or pid < 1:
            raise ValueError("page identity")
        page = get(f"/wp/v2/pages/{pid}", {"context": "edit", "_fields": "id,status,modified_gmt,content"})
        if (page.get("id") != pid or page.get("status") != "private"
                or page.get("modified_gmt") != diagnosis["modified_gmt"][key]):
            raise ValueError("revision changed since review")
        pages[key] = {"id": pid, "modified_gmt": page["modified_gmt"],
                      "raw": page["content"]["raw"]}
        pages[key]["sha256"] = sha256(pages[key]["raw"].encode()).hexdigest()
    modules = [int(n) for n in re.findall(r'\[drivehub\s+id=["\']?(\d+)["\']?\s*\]', pages["home"]["raw"], re.I)]
    if len(modules) != 5 or len(set(modules)) != 5:
        raise ValueError("unexpected module scope")
    # The previous comparison recorded timestamps and a semantic summary,
    # rather than a raw digest. Preserve this limitation in the approval record.
    baselines = [read(p) for p in folder.glob("approved-drivehub-*.dpapi")
                 if read(p).get("event") == "operator_approved_baseline"]
    if baselines:
        if len(baselines) != 1 or baselines[0]["pages"] != pages:
            raise ValueError("revision changed since review")
    else:
        record("operator_approved_baseline", pages=pages,
               evidence="operator approval of compared versions; modification times unchanged",
               limitation="previous comparison did not retain raw hashes",
               content_writes=0)
    hashes = {p["sha256"] for plan in review["offline_editorial_plan"]["pages"].values()
              for p in plan["placements"] if p["action"] == "replace"}
    if len(hashes) != 5:
        raise ValueError("image scope")
    files = {}
    for h in hashes:
        matches = [r for r in verified["files"] if r["expected_sha256"] == h and r["size_matches"]]
        if len(matches) != 1 or not re.fullmatch(r"[A-Za-z0-9_-]+", matches[0]["id"]):
            raise ValueError("file mapping")
        files[matches[0]["id"]] = matches[0]
    results, used = [], set()
    for mid in modules:
        module = get(f"/drivehub/v1/modules/{mid}")
        config = module.get("config") or {}
        folders = config.get("folders") or []
        if (str(module.get("id")) != str(mid) or module.get("status") != "active"
                or config.get("requireLogin") is not True or config.get("allFolders") is not False
                or config.get("allowedRoles") != ["administrator"] or len(folders) != 1):
            raise ValueError("module restrictions")
        fid = folders[0].get("id")
        if fid not in files or fid in used or config.get("accountId") != verified["account_id"]:
            raise ValueError("module mapping")
        used.add(fid)
        row = files[fid]
        prior = row.get("permissions") or []
        allowed = {p["id"] for p in prior if p.get("type") == "user" and p.get("id")}
        perms = get(f"/drivehub/v1/files/{fid}/permissions",
                    {"account_id": verified["account_id"]}).get("permissions")
        restricted = permission_state(perms, allowed) == "restricted"
        def summarize(rows):
            if not isinstance(rows, list) or not all(isinstance(p, dict) for p in rows):
                return []
            return sorted((str(p.get("type")), str(p.get("role")), bool(p.get("id"))) for p in rows)
        results.append({"module_id": mid, "file_id": fid, "sha256_expected": row["expected_sha256"],
                        "permissions_restricted": restricted,
                        "current_permission_summary": summarize(perms),
                        "prior_permission_summary": summarize(prior),
                        "same_types_roles": sorted((a,b) for a,b,_ in summarize(perms)) ==
                                            sorted((a,b) for a,b,_ in summarize(prior))})
    record("mapping_verification", mappings=results, content_writes=0,
           limits="Metadata and permission checks only; remote bytes and visual rendering not verified.")
    print(json.dumps({"approved_pages": len(pages), "modules_checked": len(results),
                      "restricted_permissions": sum(r["permissions_restricted"] for r in results),
                      "same_permission_types_roles": sum(r["same_types_roles"] for r in results),
                      "permission_summaries": [r["current_permission_summary"] for r in results],
                      "content_writes": 0, "private_audit": "verified",
                      "prior_raw_hash_available": False}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        known = {"target", "ambiguous reference", "read failed", "page identity",
                 "revision changed since review", "unexpected module scope", "audit protection",
                 "audit verification", "image scope", "file mapping", "module restrictions", "module mapping"}
        print(json.dumps({"state": "stopped", "reason": str(error) if str(error) in known
                          else type(error).__name__, "content_writes": 0}))
        raise SystemExit(1) from None

"""Verify whether the approved DriveHub replacements are already present."""
from hashlib import sha256
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import runpy
from datetime import datetime, timezone
from uuid import uuid4

from camalanca.drivehub_html_plan import html_placement_plan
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
        path = path.resolve()
        if not path.is_relative_to(root):
            raise ValueError("private reference")
        return json.loads(_unprotect_dpapi(path.read_bytes()))
    folder = one(root, "media-binary-backup-*")
    events = [read(p) for p in folder.glob("approved-drivehub-*.dpapi")]
    baseline = [e for e in events if e["event"] == "operator_approved_baseline"]
    mappings = [e for e in events if e["event"] == "mapping_verification"]
    if len(baseline) != 1 or not mappings:
        raise ValueError("approval reference")
    mapping = max(mappings, key=lambda e: e["utc"])["mappings"]
    approval = read(one(folder, "operator-review-*.dpapi"))
    review = read(one(folder, "review-*.dpapi"))
    refs = [read(p) for p in one(root, "*cleanup*").glob("*.dpapi")]
    refs = [r for r in refs if "candidate" in r]
    if len(refs) != 1:
        raise ValueError("snapshot reference")
    snapshot = read(Path(refs[0]["snapshot"]))
    pages = review["offline_editorial_plan"]["pages"]
    by_hash = {r["sha256_expected"]: r["module_id"] for r in mapping}
    if len(by_hash) != 5:
        raise ValueError("mapping scope")
    home = snapshot["pages"]["home"]["content"]["raw"]
    placements = [dict(p, module_id=by_hash[p["sha256"]]) if p["action"] == "replace" else p
                  for p in pages["home"]["placements"]]
    intended = html_placement_plan(home, sha256(home.encode()).hexdigest(), placements)["content"]
    if intended != baseline[0]["pages"]["home"]["raw"]:
        raise ValueError("candidate differs")
    if any(p["action"] == "replace" for k, v in pages.items() if k != "home" for p in v["placements"]):
        raise ValueError("unexpected additional replacements")
    target, credentials = load_staging_session(index_path, expected)
    transport = _verified_staging(target, credentials, HTTPSConnection).transport
    results = {}
    for key in ("home", "association", "temporary_exhibition", "purocielo_history"):
        approved = baseline[0]["pages"].get(key)
        pid = approval["pages"][key]["id"]
        expected_hash = approved["sha256"] if approved else approval["pages"][key]["sha256"]
        route = f"/wp/v2/pages/{pid}"
        response = transport._request(target.rest_url + route, route,
                                      {"context": "edit", "_fields": "id,status,content"},
                                      target.timeout_seconds, transport.authorization)
        if (response.status != 200 or response.body.get("id") != pid
                or response.body.get("status") != "private"):
            raise ValueError("page identity")
        actual = sha256(response.body["content"]["raw"].encode()).hexdigest()
        results[key] = actual == expected_hash
    if not all(results.values()):
        raise ValueError("revision conflict")
    protect = runpy.run_path(str(Path(__file__).with_name("staging-media-audit.py")))["protect"]
    data = json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),
                           event="replacement_already_present", pages_match=results,
                           intended_home_matches=True, content_writes=0,
                           limit="Existing permission identity and remote bytes not independently certified."
                           )).encode("utf-16-le")
    blob = protect(data)
    if _unprotect_dpapi(blob).encode("utf-16-le") != data:
        raise ValueError("audit protection")
    path = folder / ("replacement-reconciliation-" + uuid4().hex + ".dpapi")
    with path.open("xb") as stream:
        stream.write(blob)
        stream.flush()
        os.fsync(stream.fileno())
    if path.read_bytes() != blob:
        raise ValueError("audit verification")
    print(json.dumps({"pages_matching": len(results), "replacements_already_present": 5,
                      "content_writes": 0, "private_audit": "verified"}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        known = {"target", "ambiguous reference", "private reference", "approval reference",
                 "mapping scope", "snapshot reference", "candidate differs",
                 "unexpected additional replacements", "page identity", "revision conflict",
                 "audit protection", "audit verification"}
        print(json.dumps({"state": "stopped", "reason": str(error) if str(error) in known
                          else type(error).__name__, "content_writes": 0}))
        raise SystemExit(1) from None

"""Compare the four approved private pages using GET only."""
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPSConnection
import json
import os
from pathlib import Path

from camalanca.staging import _verified_staging
from camalanca.staging_session import _unprotect_dpapi, load_staging_session


def main():
    index_path = Path(os.environ["CDM_SESSION_INDEX"]).resolve()
    repo = Path(__file__).resolve().parents[2]
    index = json.loads(index_path.read_text(encoding="utf-8-sig"))
    expected = os.environ.get("CDM_VERIFIED_STAGING_BASE")
    root = Path(index["association_review"]["mapping"]).resolve().parent
    if (not expected or expected != index["target"]["expected_site_base"]
            or index_path.is_relative_to(repo) or root.is_relative_to(repo)):
        raise ValueError("private staging target required")
    folders = list(root.glob("media-binary-backup-*"))
    if len(folders) != 1:
        raise ValueError("ambiguous reference")
    approvals = list(folders[0].glob("operator-review-*.dpapi"))
    if len(approvals) != 1:
        raise ValueError("ambiguous approval")
    approval = json.loads(_unprotect_dpapi(approvals[0].read_bytes()))
    keys = ("home", "association", "temporary_exhibition", "purocielo_history")
    if set(approval["pages"]) != set(keys):
        raise ValueError("unexpected scope")
    ids = [approval["pages"][k]["id"] for k in keys]
    if any(type(i) is not int or i < 1 for i in ids) or len(set(ids)) != len(keys):
        raise ValueError("invalid page identity")
    target, credentials = load_staging_session(index_path, expected)
    client = _verified_staging(target, credentials, HTTPSConnection)
    transport = client.transport
    results = {}
    for key, pid in zip(keys, ids):
        route = f"/wp/v2/pages/{pid}"
        response = transport._request(target.rest_url + route, route,
                                     {"context": "edit", "_fields": "id,status,modified_gmt,content"},
                                     target.timeout_seconds, transport.authorization)
        if response.status != 200 or not isinstance(response.body, dict):
            raise ValueError("page read failed")
        page = response.body
        if page.get("id") != pid or not isinstance(page.get("content", {}).get("raw"), str):
            raise ValueError("page identity invalid")
        observed = sha256(page["content"]["raw"].encode()).hexdigest()
        results[key] = {"private": page.get("status") == "private",
                        "revision_matches": observed == approval["pages"][key]["sha256"],
                        "modified_gmt": page.get("modified_gmt")}
    print(json.dumps({"pages": results, "content_writes": 0}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"state": "stopped", "error_type": type(error).__name__, "content_writes": 0}))
        raise SystemExit(1) from None

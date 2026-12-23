"""Create one authorized, private staging page and one restricted DriveHub module."""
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

from camalanca.staging import _verified_staging
from camalanca.staging_session import _unprotect_dpapi, load_staging_session


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--expected-site", required=True)
    parser.add_argument("--create-authorized", action="store_true", required=True)
    args = parser.parse_args()
    protect = runpy.run_path(str(Path(__file__).with_name("staging-media-audit.py")))["protect"]
    index_path = Path(os.environ["CDM_SESSION_INDEX"])
    index = json.loads(index_path.read_text(encoding="utf-8-sig"))
    mapping = Path(index["association_review"]["editorial_history_contacts_20261208"]["mapping"])
    root = mapping.parent
    if root.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("private storage")

    def private_read(path):
        return json.loads(_unprotect_dpapi(path.read_bytes()))

    folder = max(root.glob("media-binary-backup-*"), key=lambda p: p.stat().st_mtime)
    for previous in folder.glob("private-trial-*"):
        if any(private_read(event).get("event") == "module_create_intent" for event in previous.glob("*.dpapi")):
            raise ValueError("previous trial requires reconciliation")
    prep = max(folder.glob("drivehub-upload-prep-*"), key=lambda p: p.stat().st_mtime)
    read_latest = lambda pattern: private_read(max(folder.glob(pattern), key=lambda p: p.stat().st_mtime))
    approval = read_latest("operator-review-*.dpapi")
    verified = read_latest("drive-verification-*.dpapi")
    image = private_read(prep / "mapping.dpapi")["files"][0]
    if image["sha256"] not in {r["sha256"] for r in approval["image_scope"]}:
        raise ValueError("image approval")
    matches = [r for r in verified["files"] if r["expected_sha256"] == image["sha256"]
               and r["size_matches"]]
    if len(matches) != 1:
        raise ValueError("file mapping")
    selected = matches[0]
    target, credentials = load_staging_session(index_path, args.expected_site)
    client = _verified_staging(target, credentials, HTTPSConnection)
    origin = urlsplit(target.wordpress_url)
    auth = client.transport.authorization

    def request(method, route, params=None, payload=None, authenticated=True):
        query = urlencode({"rest_route": route, **(params or {})})
        headers = {"Accept": "application/json"}
        if authenticated:
            headers["Authorization"] = auth
        body = None
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        conn = HTTPSConnection(origin.hostname, origin.port or 443, timeout=30)
        try:
            conn.request(method, origin.path.rstrip("/") + "/?" + query, body=body, headers=headers)
            response = conn.getresponse()
            status = response.status
            data = response.read(2_000_001)
            if len(data) > 2_000_000 or "application/json" not in (response.getheader("Content-Type") or ""):
                raise ValueError("response")
            return status, json.loads(data)
        finally:
            conn.close()

    def get(route, params=None):
        status, data = request("GET", route, params)
        if status != 200:
            raise ValueError("read denied")
        return data

    plugin = get("/wp/v2/plugins/drivehub/drivehub", {"context": "edit", "_fields": "version,status"})
    caps = get("/wp/v2/users/me", {"context": "edit", "_fields": "capabilities"})["capabilities"]
    if plugin.get("version") != "1.11.10" or plugin.get("status") != "active" or not all(
            caps.get(k) is True for k in ("manage_options", "edit_pages", "publish_pages", "read_private_pages")):
        raise ValueError("version or capability")
    for row in approval["pages"].values():
        page = get("/wp/v2/pages/" + str(row["id"]), {"context": "edit", "_fields": "id,status,content"})
        if (page["id"] != row["id"] or page["status"] != "private"
                or sha256(page["content"]["raw"].encode()).hexdigest() != row["sha256"]):
            raise ValueError("revision conflict")
    account = verified["account_id"]
    listing = get("/drivehub/v1/files", {"folder_id": verified["folder_id"], "account_id": account, "page_size": 100})
    rows = [r for r in listing.get("files", []) if r.get("id") == selected["id"] and r.get("name") == image["file"]]
    if listing.get("nextPageToken") or len(rows) != 1 or rows[0].get("mimeType") != "image/webp":
        raise ValueError("file identity")
    item = rows[0]
    if str(item.get("size")) != str((prep / image["file"]).stat().st_size):
        raise ValueError("file size")
    for file_id in (verified["folder_id"], item["id"]):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", file_id):
            raise ValueError("file id")
        perms = get("/drivehub/v1/files/" + file_id + "/permissions", {"account_id": account})["permissions"]
        if not isinstance(perms, list) or any(p.get("type") in ("anyone", "domain", "group") for p in perms):
            raise ValueError("sharing")
    marker = uuid4().hex
    name = "CDM prova privata immagine " + marker
    slug = "cdm-prova-privata-" + marker
    if get("/wp/v2/pages", {"slug": slug, "context": "edit", "_fields": "id"}):
        raise ValueError("slug collision")
    journal = folder / ("private-trial-" + marker)
    journal.mkdir()

    def record(event, **details):
        raw = json.dumps({"utc": datetime.now(timezone.utc).isoformat(), "event": event, **details},
                         ensure_ascii=False).encode("utf-16-le")
        encrypted = protect(raw)
        if _unprotect_dpapi(encrypted).encode("utf-16-le") != raw:
            raise ValueError("journal encryption")
        with (journal / (uuid4().hex + ".dpapi")).open("xb") as stream:
            stream.write(encrypted)
            stream.flush()
            os.fsync(stream.fileno())

    config = {"requireLogin": True, "allowedRoles": ["administrator"], "allFolders": False,
              "privateFolders": False, "allowDownload": False, "allowUpload": False,
              "accountId": account, "folders": [{"id": item["id"], "name": item["name"],
                                                "mimeType": item["mimeType"], "accountId": account}],
              "columns": 1, "showFileName": False}
    payload = {"name": name, "type": "gallery", "config": config}
    record("module_create_intent", payload=payload, page_slug=slug, expected_sha256=image["sha256"])
    module_id = None
    page_id = None
    try:
        status, result = request("POST", "/drivehub/v1/modules", payload=payload)
        if status not in (200, 201) or not isinstance(result.get("id"), int) or result["id"] < 1:
            raise ValueError("module response")
        module_id = result["id"]
        record("module_created", module_id=module_id)
        module = get("/drivehub/v1/modules/" + str(module_id))
        actual = module.get("config") or {}
        if (module.get("id") is None or int(module["id"]) != module_id or module.get("name") != name
                or module.get("type") != "gallery" or actual.get("requireLogin") is not True
                or actual.get("allowedRoles") != ["administrator"] or actual.get("allFolders")
                or len(actual.get("folders", [])) != 1 or actual["folders"][0].get("id") != item["id"]):
            raise ValueError("module verification")
        status, _ = request("GET", "/drivehub/v1/files", {"module_id": module_id}, authenticated=False)
        if status not in (401, 403):
            raise ValueError("anonymous module access")
        content = "<!-- wp:shortcode -->\n[drivehub id=\"" + str(module_id) + "\"]\n<!-- /wp:shortcode -->"
        page_payload = {"title": name, "slug": slug, "status": "private", "content": content,
                        "comment_status": "closed", "ping_status": "closed"}
        record("page_create_intent", payload=page_payload, module_id=module_id)
        status, result = request("POST", "/wp/v2/pages", payload=page_payload)
        if status not in (200, 201) or not isinstance(result.get("id"), int) or result["id"] < 1:
            raise ValueError("page response")
        page_id = result["id"]
        record("page_created", page_id=page_id, module_id=module_id)
        page = get("/wp/v2/pages/" + str(page_id), {"context": "edit", "_fields": "id,status,slug,content"})
        if page["id"] != page_id or page["status"] != "private" or page["content"]["raw"] != content:
            raise ValueError("page verification")
        status, _ = request("GET", "/wp/v2/pages/" + str(page_id), authenticated=False)
        if status not in (401, 403, 404):
            raise ValueError("anonymous page access")
        rendered = page["content"].get("rendered", "")
        record("verified_private", page_id=page_id, module_id=module_id,
               rendered_gallery="drivehub-gallery" in rendered)
        print(json.dumps({"state": "private_created", "page_id": page_id, "module_id": module_id,
                          "rendered_gallery": "drivehub-gallery" in rendered}))
    except Exception as error:
        record("stopped_no_retry", module_id=module_id, page_id=page_id, error_type=type(error).__name__)
        if module_id is not None:
            record("deactivate_intent", module_id=module_id)
            status, _ = request("POST", "/drivehub/v1/modules/" + str(module_id), payload={"status": "inactive"})
            if status != 200 or get("/drivehub/v1/modules/" + str(module_id)).get("status") != "inactive":
                record("deactivation_unverified", module_id=module_id)
            else:
                record("deactivated", module_id=module_id)
        raise


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("Prova interrotta senza retry automatico (" + type(exc).__name__ + ").")
        raise SystemExit(1)

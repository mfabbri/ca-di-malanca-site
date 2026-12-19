"""Replace the legacy photo on the mapped private DriveHub staging page."""
import argparse
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import re
import uuid
from urllib.parse import urlencode, urlsplit


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Parents(HTMLParser):
    void = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__()
        self.stack = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.void:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.stack:
            del self.stack[len(self.stack) - 1 - self.stack[::-1].index(tag):]


def replace_photo(raw, module):
    if not re.fullmatch(r"[1-9][0-9]*", str(module)):
        raise ValueError("Invalid photo module")
    shortcode = f'[drivehub id="{module}"]'
    if not re.search(r"\[drivehub\s+id=[\"']?" + str(module) + r"[\"']?\s*\]", raw, re.I):
        raise ValueError("Mapped photo module missing")
    matches = [m for m in re.finditer(r"<img\b[^>]*>", raw, re.I | re.S)
               if re.search(r"https?://(?:drive\.google\.com|[^/]*googleusercontent\.com|docs\.google\.com)/", m.group(), re.I)]
    if len(matches) != 1:
        raise ValueError("Legacy image is ambiguous")
    match = matches[0]
    blocks = list(re.finditer(r"<!--\s*(/?)wp:([\w/-]+)\b.*?-->", raw[:match.start()], re.S))
    if not blocks or blocks[-1].group(1) or blocks[-1].group(2) != "html":
        raise ValueError("Image is outside the expected HTML block")
    parents = Parents()
    parents.feed(raw[:match.start()])
    if any(tag in parents.stack for tag in ("a", "script", "style", "textarea")):
        raise ValueError("Image has an unsafe parent")
    return raw[:match.start()] + shortcode + raw[match.end():]


def deduplicate_photo(raw, module):
    if not re.fullmatch(r"[1-9][0-9]*", str(module)) or "cdm-drivehub-foto-collaudo" in raw:
        raise ValueError("Invalid module or existing anchor")
    pattern = r"\[drivehub\s+id=[\"']?" + str(module) + r"[\"']?\s*\]"
    hits = list(re.finditer(pattern, raw, re.I))
    if len(hits) != 2:
        raise ValueError("Expected exactly two photo instances")
    block = re.compile(r"<!--\s*wp:shortcode\s*-->\s*(" + pattern
                       + r")\s*<!--\s*/wp:shortcode\s*-->", re.I | re.S)
    matches = list(block.finditer(raw))
    if len(matches) != 1 or matches[0].start(1) != hits[1].start():
        raise ValueError("Second photo is not the expected shortcode block")
    last = matches[0]
    link = ('<!-- wp:paragraph --><p><a href="#cdm-drivehub-foto-collaudo">'
            'Vai alla galleria fotografica DriveHub</a></p><!-- /wp:paragraph -->')
    raw = raw[:last.start()] + link + raw[last.end():]
    first = hits[0]
    return (raw[:first.start()] + '<div id="cdm-drivehub-foto-collaudo"></div>'
            + raw[first.start():])


def write_private(path, data):
    with path.open("x", encoding="utf-8", newline="") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def update_state(path, state):
    temp = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    write_private(temp, json.dumps(state, ensure_ascii=False, indent=2))
    os.replace(temp, path)


def main():
    from camalanca.staging_session import load_staging_session
    from camalanca.staging import _verified_staging

    parser = argparse.ArgumentParser()
    parser.add_argument("--expected-site", required=True)
    parser.add_argument("--apply-authorized", action="store_true", required=True)
    parser.add_argument("--deduplicate", action="store_true")
    args = parser.parse_args()
    index_path = Path(os.environ["CDM_SESSION_INDEX"])
    index = json.loads(index_path.read_text(encoding="utf-8-sig"))
    state_path = Path(index["drivehub_trial"]["module_state"])
    state = json.loads(state_path.read_text(encoding="utf-8-sig"))
    target, credentials = load_staging_session(index_path, args.expected_site)
    client = _verified_staging(target, credentials, HTTPSConnection)
    page_id = int(state["page_id"])
    if page_id <= 0:
        raise ValueError("Invalid page")
    route = f"/wp/v2/pages/{page_id}"

    def read_page():
        return client._get(route, {"context": "edit", "_fields": "id,status,modified_gmt,content"}).body

    def validate(page):
        if page.get("id") != page_id or page.get("status") != "private":
            raise ValueError("Page identity or status changed")
        return page["content"]["raw"]

    page = read_page()
    raw = validate(page)
    if sha(raw) != state["content_sha256"]:
        raise ValueError("Mapping conflict")
    if not page.get("modified_gmt"):
        raise ValueError("Revision timestamp missing")
    linked = []
    for key in ("drive_storage_trial",):
        path = Path(index[key]["mapping"])
        mapping = json.loads(path.read_text(encoding="utf-8-sig"))
        if int(mapping["id"]) != page_id or mapping["content_sha256"] != sha(raw):
            raise ValueError("Linked mapping conflict")
        linked.append((path, mapping))
    path = Path(index["drivehub_trial"]["public_pdf_state"])
    mapping = json.loads(path.read_text(encoding="utf-8-sig"))
    if int(mapping["page_id"]) != page_id or mapping["content_sha256"] != sha(raw):
        raise ValueError("PDF mapping conflict")
    linked.append((path, mapping))
    candidate = (deduplicate_photo if args.deduplicate else replace_photo)(raw, state["modules"]["photo"])
    stamp = datetime.now(timezone.utc).isoformat()
    folder = Path(index["drivehub_trial"]["directory"]) / ("page-edit-" + uuid.uuid4().hex)
    folder.mkdir()
    write_private(folder / "before.json", json.dumps(page, ensure_ascii=False))
    write_private(folder / "state-before.json", json.dumps(state, ensure_ascii=False))
    write_private(folder / "candidate.html", candidate)
    for number, (_, mapping) in enumerate(linked):
        write_private(folder / f"linked-before-{number}.json", json.dumps(mapping, ensure_ascii=False))

    def audit(event, **details):
        with (folder / "audit.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"utc": datetime.now(timezone.utc).isoformat(),
                                     "event": event, **details}) + "\n")
            stream.flush()
            os.fsync(stream.fileno())

    def record(outcome, **details):
        state.setdefault("editorial_checks", []).append(
            {"utc": stamp, "operation": "deduplicate_photo" if args.deduplicate else "replace_legacy_photo", "outcome": outcome,
             "audit": str(folder / "audit.jsonl"), **details})
        update_state(state_path, state)

    latest = read_page()
    local_unchanged = all(json.loads(p.read_text(encoding="utf-8-sig")) == m for p, m in linked)
    if (validate(latest) != raw or latest.get("modified_gmt") != page.get("modified_gmt")
            or not local_unchanged or json.loads(state_path.read_text(encoding="utf-8-sig")) != state):
        audit("conflict_before_write")
        record("conflict_before_write")
        raise ValueError("Page changed before write")
    parts = urlsplit(target.wordpress_url)
    path = parts.path + "/?" + urlencode({"rest_route": route, "context": "edit"})
    authorization = client.transport.authorization
    if not authorization:
        raise ValueError("Verified authorization missing")
    audit("write_intent", before_sha256=sha(raw), expected_sha256=sha(candidate),
          modified_gmt=page.get("modified_gmt"))
    connection = HTTPSConnection(parts.hostname, parts.port or 443, timeout=30)
    try:
        connection.request("POST", path, body=json.dumps({"content": candidate}).encode("utf-8"),
                           headers={"Authorization": authorization, "Accept": "application/json",
                                    "Content-Type": "application/json"})
        response = connection.getresponse()
        status = response.status
        response.read(2_000_001)
        audit("write_response", status=status)
    except Exception as error:
        audit("write_uncertain", error_type=type(error).__name__)
    finally:
        connection.close()
    # Never retry a write with an uncertain result.
    after = read_page()
    saved = validate(after)
    write_private(folder / "after.json", json.dumps(after, ensure_ascii=False))
    if saved != candidate:
        audit("verification_failed", observed_sha256=sha(saved))
        record("verification_failed", observed_sha256=sha(saved))
        raise ValueError("Saved content differs; reconcile before retry")
    audit("verified", content_sha256=sha(saved), status=after["status"])
    state["content_sha256"] = sha(saved)
    for path, mapping in linked:
        if json.loads(path.read_text(encoding="utf-8-sig")) != mapping:
            audit("mapping_conflict")
            raise ValueError("Linked mapping changed after write")
        mapping["content_sha256"] = sha(saved)
        update_state(path, mapping)
    record("verified", content_sha256=sha(saved), modified_gmt=after.get("modified_gmt"))
    print("Private staging page updated and verified.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Page edit stopped: " + type(error).__name__)
        raise SystemExit(1) from None

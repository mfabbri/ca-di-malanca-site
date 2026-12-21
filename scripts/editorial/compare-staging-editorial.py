"""Compare two approved private staging pages using GET only."""
from collections import Counter
from difflib import SequenceMatcher
from hashlib import sha256
from html.parser import HTMLParser
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import re

from camalanca.staging import _verified_staging
from camalanca.staging_session import _unprotect_dpapi, load_staging_session


class EditorialText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lines, self.tags, self.hidden = [], Counter(), 0

    def handle_starttag(self, tag, attrs):
        self.tags[tag] += 1
        if tag in ("script", "style", "textarea"):
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "textarea") and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden and data.strip():
            text = " ".join(data.split())
            text = re.sub(r"https?://\S+", "[URL]", text)
            text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[email]", text)
            text = re.sub(r"(?<!\w)\+?\d[\d ()-]{7,}\d(?!\w)", "[numero]", text)
            self.lines.append(text)


def parse(raw):
    parser = EditorialText()
    parser.feed(raw)
    parser.close()
    return parser


def main():
    index_path = Path(os.environ["CDM_SESSION_INDEX"]).resolve()
    index = json.loads(index_path.read_text(encoding="utf-8-sig"))
    expected = os.environ.get("CDM_VERIFIED_STAGING_BASE")
    root = Path(index["association_review"]["mapping"]).resolve().parent
    repo = Path(__file__).resolve().parents[2]
    if (not expected or expected != index["target"]["expected_site_base"]
            or root.is_relative_to(repo) or index_path.is_relative_to(repo)):
        raise ValueError("target")
    def read(path):
        path = path.resolve()
        if not path.is_relative_to(root):
            raise ValueError("private reference")
        return json.loads(_unprotect_dpapi(path.read_bytes()))
    def one(parent, pattern):
        matches = list(parent.glob(pattern))
        if len(matches) != 1:
            raise ValueError("reference")
        return matches[0]
    folder = one(root, "media-binary-backup-*")
    approval = read(one(folder, "operator-review-*.dpapi"))
    cleanup = one(root, "*cleanup*")
    refs = [read(p) for p in cleanup.glob("*.dpapi")]
    refs = [r for r in refs if "candidate" in r]
    if len(refs) != 1:
        raise ValueError("snapshot reference")
    snapshot = read(Path(refs[0]["snapshot"]))
    keys = ("home", "association")
    for key in keys:
        base = snapshot["pages"][key]
        approved = approval["pages"][key]
        if (base["id"] != approved["id"] or
                sha256(base["content"]["raw"].encode()).hexdigest() != approved["sha256"]):
            raise ValueError("approved snapshot mismatch")
    target, credentials = load_staging_session(index_path, expected)
    transport = _verified_staging(target, credentials, HTTPSConnection).transport
    results = {}
    for key in keys:
        base = snapshot["pages"][key]["content"]["raw"]
        pid = approval["pages"][key]["id"]
        route = f"/wp/v2/pages/{pid}"
        response = transport._request(target.rest_url + route, route,
                                     {"context": "edit", "_fields": "id,status,modified_gmt,content"},
                                     target.timeout_seconds, transport.authorization)
        if response.status != 200 or response.body.get("id") != pid or response.body.get("status") != "private":
            raise ValueError("page identity")
        current = response.body["content"]["raw"]
        before, after = parse(base), parse(current)
        changes = []
        for op, a, b, c, d in SequenceMatcher(None, before.lines, after.lines, autojunk=False).get_opcodes():
            if op != "equal":
                changes.append({"type": op, "approved": before.lines[a:b], "current": after.lines[c:d]})
        results[key] = {"raw_matches": base == current, "modified_gmt": response.body.get("modified_gmt"),
                        "tag_count_changes": {tag: [before.tags[tag], after.tags[tag]]
                                              for tag in sorted(before.tags.keys() | after.tags.keys())
                                              if before.tags[tag] != after.tags[tag]},
                        "text_changes": changes}
    print(json.dumps({"pages": results, "content_writes": 0}, ensure_ascii=True))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"state": "stopped", "error_type": type(error).__name__, "content_writes": 0}))
        raise SystemExit(1) from None

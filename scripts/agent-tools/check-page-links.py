"""Verify published frontend links. Requires an explicit --live flag."""
import argparse
import json
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit, parse_qs, urlencode, urlunsplit

from camalanca.link_verification import fetch, inside, verify


def redact(url):
    try:
        u = urlsplit(url)
        if not u.hostname:
            return "[redacted]"
        ids = parse_qs(u.query).get("page_id", [])
        query = urlencode({"page_id": ids[0]}) if ids and ids[0].isdigit() else ""
        return urlunsplit((u.scheme, u.hostname, u.path, query, ""))
    except ValueError:
        return "[redacted]"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True, help="HTTPS site base")
    parser.add_argument("--pages", required=True, help="Private JSON URL-to-published-ID mapping")
    parser.add_argument("--navigation", required=True, type=Path, help="Private JSON source-to-required-navigation-URLs mapping")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--live", action="store_true")
    mode.add_argument("--snapshots", type=Path, help="Private JSON URL-to-HTTP-snapshot manifest")
    args = parser.parse_args()
    with open(args.pages, encoding="utf-8-sig") as f:
        pages = json.load(f)
    if not pages or not all(inside(url, args.base) and str(i).isdigit() for url, i in pages.items()):
        parser.error("Invalid site or page mapping")
    get = fetch
    if args.snapshots:
        manifest = json.loads(args.snapshots.read_text(encoding="utf-8-sig"))
        root = args.snapshots.parent.resolve()
        def get(url, base):
            entry = manifest.get(url)
            if not entry:
                return 0, url, ""
            path = (root / entry["html"]).resolve()
            if not path.is_relative_to(root):
                raise ValueError("Snapshot outside manifest directory")
            return entry["status"], entry["final"], path.read_text(encoding="utf-8")
    navigation = json.loads(args.navigation.read_text(encoding="utf-8-sig"))
    if not isinstance(navigation, dict) or not all(
        isinstance(v, list) and v and all(isinstance(h, str) for h in v)
        for v in navigation.values()
    ):
        parser.error("Invalid navigation mapping")
    results = verify(args.base, pages, get, navigation)
    for source, target, status in results:
        if status != "ok":
            print(json.dumps({"source": redact(source), "target": redact(target), "status": status}, ensure_ascii=True))
    print(json.dumps(dict(Counter(status for _, _, status in results))))
    return int(any(status not in ("ok", "non_http") for _, _, status in results))


if __name__ == "__main__":
    raise SystemExit(main())

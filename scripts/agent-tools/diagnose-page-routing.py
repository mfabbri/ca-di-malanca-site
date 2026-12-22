"""Trace staging routing variants without browser access or credentials."""
import argparse
import json
from pathlib import Path

from camalanca.link_verification import inside
from camalanca.routing_diagnostics import trace, redact_url


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", required=True)
    p.add_argument("--pages", type=Path, required=True, help="Private JSON URL-to-published-ID mapping")
    p.add_argument("--live", action="store_true", required=True)
    args = p.parse_args()
    pages = json.loads(args.pages.read_text(encoding="utf-8-sig"))
    if not pages or not all(inside(url, args.base) and str(i).isdigit() for url, i in pages.items()):
        p.error("Invalid page mapping")
    for url, i in pages.items():
        root = args.base.rstrip("/")
        for name, target in (
            ("permalink", url), ("query", f"{root}/?page_id={i}"),
            ("preview", f"{root}/?page_id={i}&preview=true"),
            ("index", f"{root}/index.php?page_id={i}"),
        ):
            print(json.dumps({"id": i, "variant": name, "target": redact_url(target),
                              **trace(target, root)}, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

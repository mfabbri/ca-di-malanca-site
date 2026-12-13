import argparse
import json
from pathlib import Path
import sys

from .client import Client, ClientError, FixtureTransport, load_target
from .draft import plan_draft
from .media import check_media
from .media_plan import plan_media
from .preview import preview_source


def options(parser):
    parser.add_argument("--env", default="staging", help="Ambiente fittizio (default: staging)")
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--fixtures", required=True, type=Path, help="Risposte HTTP sintetiche; rete assente")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="camalanca", description="CLI editoriale offline.")
    commands = parser.add_subparsers(dest="command", required=True)
    doctor = commands.add_parser("doctor", help="Verifica configurazione e identità WordPress simulata")
    options(doctor)
    pages = commands.add_parser("pages").add_subparsers(dest="operation", required=True)
    options(pages.add_parser("list"))
    get = pages.add_parser("get")
    get.add_argument("id", type=int)
    options(get)
    media = commands.add_parser("media").add_subparsers(dest="operation", required=True)
    check = media.add_parser("check", help="Controlla un lotto di media locali")
    check.add_argument("manifest", type=Path)
    media_plan = media.add_parser("plan", help="Pianifica un lotto di media locali senza scritture")
    media_plan.add_argument("manifest", type=Path)
    media_plan.add_argument("--snapshot", required=True, type=Path)
    media_plan.add_argument("--dry-run", action="store_true", required=True)
    preview = commands.add_parser("preview", help="Genera una preview editoriale locale")
    preview.add_argument("source", type=Path)
    preview.add_argument("--format", choices=("json", "html"), default="json")
    draft = commands.add_parser("draft", help="Prepara un piano locale per una bozza")
    draft.add_argument("source", type=Path)
    draft.add_argument("--snapshot", required=True, type=Path)
    draft.add_argument("--dry-run", action="store_true", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "preview":
            data = preview_source(args.source, html=args.format == "html")
            if args.format == "html":
                print(data)
                return 0
        elif args.command == "media":
            if args.operation == "check":
                data = check_media(args.manifest)
            else:
                data = plan_media(args.manifest, args.snapshot)
        elif args.command == "draft":
            data = plan_draft(args.source, args.snapshot)
        else:
            target = load_target(args.config, args.env)
            client = Client(target, FixtureTransport(args.fixtures, target))
            if args.command == "doctor":
                data = client.doctor()
            elif args.operation == "list":
                data = client.pages_list()
            else:
                data = client.pages_get(args.id)
        print(json.dumps({"mode": "offline", "data": data}, ensure_ascii=True, indent=2))
        return 0
    except ClientError as error:
        print(f"camalanca: {error}", file=sys.stderr)
        return 1

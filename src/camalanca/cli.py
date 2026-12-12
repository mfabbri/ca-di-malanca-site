import argparse
import json
from pathlib import Path
import sys

from .client import Client, ClientError, FixtureTransport, load_target


def options(parser):
    parser.add_argument("--env", default="staging", help="Ambiente fittizio (default: staging)")
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--fixtures", required=True, type=Path, help="Risposte HTTP sintetiche; rete assente")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="camalanca", description="T03 offline: solo fixture HTTP, nessuna rete.")
    commands = parser.add_subparsers(dest="command", required=True)
    doctor = commands.add_parser("doctor", help="Verifica configurazione e identità WordPress simulata")
    options(doctor)
    pages = commands.add_parser("pages").add_subparsers(dest="operation", required=True)
    options(pages.add_parser("list"))
    get = pages.add_parser("get")
    get.add_argument("id", type=int)
    options(get)
    args = parser.parse_args(argv)
    try:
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

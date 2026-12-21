import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

from .client import Client, ClientError, FixtureTransport, load_target, read_json
from .draft import diff_draft, plan_draft, plan_draft_batch, reconcile_draft, reconcile_draft_batch
from .draft_inventory import load_draft_inventory
from .digital_twin import check_twin
from .frozen_release import check_frozen_release, freeze_release
from .metrics import audit_editorial_study, compare_editorial_study, compare_editorial_times
from .media import check_media
from .media_inventory import load_inventory
from .media_plan import plan_media, reconcile_media
from .preview import preview_source
from .pilot import pilot_readiness
from .promotion_apply import journal_status, rehearse_promotion
from .publication_apply import publication_journal_status, rehearse_publication, rehearse_release
from .release import load_release, plan_promotion
from .references import publication_check, reconcile_promotion, rewrite_release
from .staging import verify_staging_identity, verify_staging_page
from .staging_session import load_staging_session


def _read_media_plan(path):
    try:
        with path.open("rb") as stream:
            raw = stream.read(1_000_001)
        if len(raw) > 1_000_000:
            raise ValueError()
        from .client import unique_object
        envelope = json.loads(raw, object_pairs_hook=unique_object)
        plan = envelope.get("data") if isinstance(envelope, dict) and envelope.get("mode") == "offline" else None
        if not isinstance(plan, dict) or not isinstance(plan.get("items"), list):
            raise ValueError()
        encoded = json.dumps(plan["items"], sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("ascii")
        if plan.get("plan_sha256") != sha256(encoded).hexdigest():
            raise ValueError()
        return plan
    except (OSError, ValueError, TypeError, UnicodeError, RecursionError):
        raise ClientError("Piano media non valido o alterato.") from None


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
    staging_check = commands.add_parser("staging-check", help="Verifica sito e account staging con GET esplicite")
    staging_check.add_argument("--session-index", type=Path,
                               help="Indice privato; in alternativa CDM_SESSION_INDEX")
    staging_check.add_argument("--expected-site", required=True, help="Base HTTPS staging verificata indipendentemente")
    staging_check.add_argument("--live", required=True, action="store_true", help="Autorizza il controllo HTTPS di sola lettura")
    page_check = commands.add_parser("staging-page-check", help="Verifica una pagina staging autorizzata in sola lettura")
    page_check.add_argument("--session-index", type=Path, help="Indice privato o CDM_SESSION_INDEX")
    page_check.add_argument("--expected-site", required=True, help="Base staging verificata indipendentemente")
    page_check.add_argument("--page-id", required=True, type=int, help="ID della sola pagina autorizzata")
    page_check.add_argument("--live", required=True, action="store_true", help="Autorizza le GET di verifica")
    media = commands.add_parser("media").add_subparsers(dest="operation", required=True)
    check = media.add_parser("check", help="Controlla un lotto di media locali")
    check.add_argument("manifest", type=Path)
    media_plan = media.add_parser("plan", help="Pianifica un lotto di media locali senza scritture")
    media_plan.add_argument("manifest", type=Path)
    media_plan.add_argument("--snapshot", required=True, type=Path)
    media_plan.add_argument("--dry-run", action="store_true", required=True)
    media_reconcile = media.add_parser("reconcile", help="Riconcilia un piano media con uno snapshot osservato")
    media_reconcile.add_argument("--plan", required=True, type=Path)
    media_reconcile.add_argument("--snapshot", required=True, type=Path)
    inventory = media.add_parser("inventory", help="Converte un export REST completo in snapshot locale")
    inventory.add_argument("--export", required=True, type=Path)
    inventory.add_argument("--expected", required=True, type=Path)
    inventory.add_argument("--origin", required=True)
    preview = commands.add_parser("preview", help="Genera una preview editoriale locale")
    preview.add_argument("source", type=Path)
    preview.add_argument("--format", choices=("json", "html"), default="json")
    preview.add_argument("--media-plan", type=Path)
    draft = commands.add_parser("draft", help="Prepara un piano locale per una bozza")
    draft.add_argument("source", type=Path)
    draft.add_argument("--snapshot", required=True, type=Path)
    draft.add_argument("--dry-run", action="store_true", required=True)
    draft.add_argument("--media-plan", type=Path)
    for name in ("draft-reconcile", "draft-diff"):
        command = commands.add_parser(name, help="Confronta un piano bozza offline")
        command.add_argument("--plan", required=True, type=Path)
        command.add_argument("--snapshot", required=True, type=Path)
    batch = commands.add_parser("draft-batch", help="Pianifica più bozze senza scritture")
    batch.add_argument("--source", action="append", required=True, type=Path)
    batch.add_argument("--snapshot", required=True, type=Path)
    batch.add_argument("--dry-run", action="store_true", required=True)
    batch.add_argument("--media-plan", type=Path)
    batch_check = commands.add_parser("draft-batch-reconcile", help="Riconcilia un lotto offline")
    for field in ("plan", "baseline", "snapshot"):
        batch_check.add_argument("--" + field, required=True, type=Path)
    draft_inventory = commands.add_parser("draft-inventory", help="Converte un export REST di pagine offline")
    draft_inventory.add_argument("--export", required=True, type=Path)
    draft_inventory.add_argument("--identities", required=True, type=Path)
    draft_inventory.add_argument("--target", required=True)
    release = commands.add_parser("release-check", help="Valida un manifest di rilascio offline")
    freeze = commands.add_parser("release-freeze", help="Congela un pacchetto di promozione offline")
    freeze.add_argument("bundle", type=Path)
    frozen = commands.add_parser("release-frozen-check", help="Confronta un pacchetto congelato offline")
    frozen.add_argument("package", type=Path)
    frozen.add_argument("--sha256", required=True)
    frozen.add_argument("--staging", required=True, type=Path)
    frozen.add_argument("--production", required=True, type=Path)
    release.add_argument("manifest", type=Path)
    pilot = commands.add_parser("pilot-check", help="Verifica riferimenti di revisione del pilota offline")
    pilot.add_argument("manifest", type=Path)
    pilot.add_argument("--review", required=True, type=Path)
    pilot.add_argument("--require-mobile", action="store_true")
    timing = commands.add_parser("timing-compare", help="Confronta misure editoriali fornite offline")
    timing.add_argument("observations", type=Path)
    study = commands.add_parser("timing-study", help="Riepiloga attività editoriali distinte offline")
    study.add_argument("observations", type=Path)
    audit = commands.add_parser("timing-audit", help="Verifica riferimenti delle misure abbinate offline")
    audit.add_argument("observations", type=Path)
    rehearsal = commands.add_parser("promotion-rehearse", help="Simula una promozione senza rete")
    rehearsal.add_argument("bundle", type=Path)
    rehearsal.add_argument("--lost-response", action="store_true")
    publication = commands.add_parser("publication-rehearse", help="Simula la pubblicazione senza rete")
    publication.add_argument("bundle", type=Path)
    publication.add_argument("--lost-response", action="store_true")
    release_trial = commands.add_parser("release-rehearse", help="Simula promozione e pubblicazione senza rete")
    release_trial.add_argument("bundle", type=Path)
    release_trial.add_argument("--lost-promotion", action="store_true")
    release_trial.add_argument("--lost-publication", action="store_true")
    release_trial.add_argument("--pilot-review", type=Path)
    journal = commands.add_parser("promotion-journal-status", help="Legge conteggi del journal privato")
    journal.add_argument("journal", type=Path)
    journal.add_argument("--target", required=True)
    pub_journal = commands.add_parser("publication-journal-status", help="Riepiloga il journal privato di pubblicazione")
    pub_journal.add_argument("journal", type=Path)
    pub_journal.add_argument("--target", required=True)
    twin = commands.add_parser("twin-check", help="Controlla un modello GLB e le evidenze fornite")
    twin.add_argument("model", type=Path)
    twin.add_argument("--evidence", required=True, type=Path)
    promote = commands.add_parser("promote-plan", help="Pianifica una promozione senza scritture")
    promote.add_argument("manifest", type=Path)
    promote.add_argument("--staging", required=True, type=Path)
    promote.add_argument("--production", required=True, type=Path)
    promote.add_argument("--approval", required=True, type=Path)
    promote.add_argument("--dry-run", action="store_true", required=True)
    for name in ("release-render", "publish-check", "promotion-reconcile"):
        command = commands.add_parser(name, help="Verifica rilascio offline senza scritture")
        command.add_argument("manifest", type=Path)
        for field in ("staging", "production", "approval", "content", "links"):
            command.add_argument("--" + field, required=True, type=Path)
        if name == "publish-check":
            command.add_argument("--draft", required=True, type=Path)
            command.add_argument("--publication-approval", required=True, type=Path)
            command.add_argument("--pilot-review", type=Path)
        if name == "promotion-reconcile":
            command.add_argument("--current", required=True, type=Path)
            command.add_argument("--draft", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command in ("staging-check", "staging-page-check"):
            index = args.session_index or os.environ.get("CDM_SESSION_INDEX")
            if not index:
                raise ClientError("Indice privato richiesto tramite --session-index o CDM_SESSION_INDEX.")
            target, credentials = load_staging_session(Path(index), args.expected_site)
            if args.command == "staging-page-check":
                data = verify_staging_page(target, args.page_id, credentials)
            else:
                data = verify_staging_identity(target, credentials)
        elif args.command == "preview":
            media_plan = _read_media_plan(args.media_plan) if args.media_plan else None
            data = preview_source(args.source, html=args.format == "html", media_plan=media_plan)
            if args.format == "html":
                print(data)
                return 0
        elif args.command == "media":
            if args.operation == "inventory":
                data = load_inventory(args.export, args.expected, origin=args.origin)
                print(json.dumps(data, ensure_ascii=True, indent=2))
                return 0
            elif args.operation == "check":
                data = check_media(args.manifest)
            elif args.operation == "plan":
                data = plan_media(args.manifest, args.snapshot)
            else:
                data = reconcile_media(_read_media_plan(args.plan), args.snapshot)
        elif args.command in ("release-render", "publish-check", "promotion-reconcile"):
            manifest = load_release(args.manifest)["manifest"]
            try:
                staging = read_json(args.staging, 1_000_000)
                production = read_json(args.production, 2_000_000)
                approval = read_json(args.approval, 64_000)
                links = read_json(args.links, 1_000_000)
                with args.content.open("rb") as stream:
                    raw = stream.read(1_000_001)
                if len(raw) > 1_000_000:
                    raise ValueError()
                content = raw.decode("utf-8")
                if args.command == "publish-check":
                    draft = read_json(args.draft, 64_000)
                    publication = read_json(args.publication_approval, 64_000)
                elif args.command == "promotion-reconcile":
                    draft = read_json(args.draft, 64_000)
                    current = read_json(args.current, 2_000_000)
            except (OSError, ValueError, UnicodeError, RecursionError):
                raise ClientError("Evidenze di rilascio non leggibili.") from None
            if args.command == "publish-check":
                data = publication_check(manifest, staging, production, approval, content, links, draft, publication)
                if args.pilot_review:
                    try:
                        review = read_json(args.pilot_review, 64_000)
                    except (OSError, ValueError, UnicodeError, RecursionError):
                        raise ClientError("Revisioni del pilota non leggibili.") from None
                    data["pilot"] = pilot_readiness(manifest, review, require_mobile=True)
            elif args.command == "promotion-reconcile":
                data = reconcile_promotion(manifest, staging, production, current, approval, content, links, draft)
            else:
                data = rewrite_release(manifest, staging, production, approval, content, links)
        elif args.command in ("release-freeze", "release-frozen-check"):
            try:
                if args.command == "release-freeze":
                    data = freeze_release(read_json(args.bundle, 10_000_000))
                else:
                    package = read_json(args.package, 10_000_000)
                    if (isinstance(package, dict) and set(package) == {"mode", "data"}
                            and package["mode"] == "offline"):
                        package = package["data"]
                    staging = read_json(args.staging, 1_000_000)
                    production = read_json(args.production, 2_000_000)
                    data = check_frozen_release(package, args.sha256, staging, production)
            except (OSError, ValueError, UnicodeError, RecursionError):
                raise ClientError("Pacchetto o osservazioni non leggibili.") from None
        elif args.command == "release-check":
            data = load_release(args.manifest)
        elif args.command in ("promotion-rehearse", "publication-rehearse", "release-rehearse"):
            try:
                bundle = read_json(args.bundle, 3_000_000)
            except (OSError, ValueError, UnicodeError, RecursionError):
                raise ClientError("Pacchetto di prova non leggibile.") from None
            if args.command == "release-rehearse":
                try:
                    review = read_json(args.pilot_review, 64_000) if args.pilot_review else None
                except (OSError, ValueError, UnicodeError, RecursionError):
                    raise ClientError("Revisioni del pilota non leggibili.") from None
                if args.pilot_review and not isinstance(review, dict):
                    raise ClientError("Revisioni del pilota non valide.")
                data = rehearse_release(bundle, lost_promotion=args.lost_promotion,
                                        lost_publication=args.lost_publication, pilot_review=review)
            else:
                rehearse = rehearse_promotion if args.command == "promotion-rehearse" else rehearse_publication
                data = rehearse(bundle, lost_response=args.lost_response)
        elif args.command == "promotion-journal-status":
            data = journal_status(args.journal, args.target)
        elif args.command == "publication-journal-status":
            data = publication_journal_status(args.journal, args.target)
        elif args.command == "pilot-check":
            try:
                review = read_json(args.review, 64_000)
            except (OSError, ValueError, UnicodeError, RecursionError):
                raise ClientError("Revisioni del pilota non leggibili.") from None
            data = pilot_readiness(load_release(args.manifest)["manifest"], review, require_mobile=args.require_mobile)
        elif args.command in ("timing-compare", "timing-study", "timing-audit", "twin-check"):
            try:
                path = args.evidence if args.command == "twin-check" else args.observations
                evidence = read_json(path, 64_000)
            except (OSError, ValueError, UnicodeError, RecursionError):
                raise ClientError("Evidenze locali non leggibili.") from None
            if args.command == "timing-compare":
                data = compare_editorial_times(evidence)
            elif args.command == "timing-study":
                data = compare_editorial_study(evidence)
            elif args.command == "timing-audit":
                data = audit_editorial_study(evidence)
            else:
                data = check_twin(args.model, evidence)
        elif args.command == "promote-plan":
            release = load_release(args.manifest)
            try:
                staging = read_json(args.staging, 1_000_000)
                production = read_json(args.production, 2_000_000)
                approval = read_json(args.approval, 64_000)
            except (OSError, ValueError, UnicodeError, RecursionError):
                raise ClientError("Evidenze di promozione non leggibili.") from None
            data = plan_promotion(release["manifest"], staging, production, approval)
        elif args.command == "draft-inventory":
            data = load_draft_inventory(args.export, args.identities, target=args.target)
            print(json.dumps(data, ensure_ascii=True, indent=2))
            return 0
        elif args.command == "draft-batch":
            media_plan = _read_media_plan(args.media_plan) if args.media_plan else None
            data = plan_draft_batch(args.source, args.snapshot, media_plan=media_plan)
        elif args.command == "draft-batch-reconcile":
            try:
                envelope = read_json(args.plan, 10_000_000)
                if not isinstance(envelope, dict) or envelope.get("mode") != "offline":
                    raise ValueError()
            except (OSError, ValueError, UnicodeError, RecursionError):
                raise ClientError("Lotto bozze non leggibile.") from None
            data = reconcile_draft_batch(envelope.get("data"), args.baseline, args.snapshot)
        elif args.command in ("draft-reconcile", "draft-diff"):
            try:
                envelope = read_json(args.plan, 1_000_000)
                if not isinstance(envelope, dict) or envelope.get("mode") != "offline":
                    raise ValueError()
            except (OSError, ValueError, UnicodeError, RecursionError):
                raise ClientError("Piano bozza non leggibile.") from None
            compare = diff_draft if args.command == "draft-diff" else reconcile_draft
            data = compare(envelope.get("data"), args.snapshot)
        elif args.command == "draft":
            media_plan = _read_media_plan(args.media_plan) if args.media_plan else None
            data = plan_draft(args.source, args.snapshot, media_plan=media_plan)
        else:
            target = load_target(args.config, args.env)
            client = Client(target, FixtureTransport(args.fixtures, target))
            if args.command == "doctor":
                data = client.doctor()
            elif args.operation == "list":
                data = client.pages_list()
            else:
                data = client.pages_get(args.id)
        mode = "live_read_only" if args.command in ("staging-check", "staging-page-check") else "offline"
        print(json.dumps({"mode": mode, "data": data}, ensure_ascii=True, indent=2))
        return 0
    except ClientError as error:
        print(f"camalanca: {error}", file=sys.stderr)
        return 1

"""Create private local visual copies using verified, embedded local images.

DriveHub remains unconfigured locally. Existing pages are never overwritten.
"""
import argparse
import base64
from datetime import datetime, timezone
from hashlib import sha256
import html
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

from camalanca.staging_session import _unprotect_dpapi


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--apply-authorized", action="store_true")
    mode.add_argument("--plan-only", action="store_true")
    parser.add_argument("--php", required=True, type=Path)
    parser.add_argument("--wp-cli", required=True, type=Path)
    parser.add_argument("--wp-root", required=True, type=Path)
    args = parser.parse_args()
    folder = Path(os.environ["CDM_PRIVATE_MEDIA_FOLDER"]).resolve()
    root = folder.parent
    if folder.is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("private storage required")

    def read(path):
        return json.loads(_unprotect_dpapi(path.read_bytes()))

    report = read(next(folder.glob("review-*.dpapi")))
    plans = report["offline_editorial_plan"]["pages"]
    cleanup = Path(os.environ["CDM_PRIVATE_EDITORIAL_CLEANUP"]).resolve()
    if not cleanup.is_relative_to(root):
        raise ValueError("private storage required")
    ref = next(read(p) for p in cleanup.glob("*.dpapi") if "candidate" in read(p))
    snapshot = read(Path(ref["snapshot"]))
    verified = read(next(folder.glob("drive-verification-*.dpapi")))
    prep = max(folder.glob("drivehub-upload-prep-*"), key=lambda p: p.stat().st_mtime)
    files = {f["expected_sha256"]: f for f in verified["files"]}
    bridge = Path(__file__).with_name("local-private-copy.php").resolve()
    command = [str(args.php.resolve()), str(args.wp_cli.resolve()),
               "--path=" + str(args.wp_root.resolve()), "--skip-plugins",
               "--skip-themes", "eval-file", str(bridge)]

    def wp(request):
        result = subprocess.run(command, input=json.dumps(request, ensure_ascii=False),
                                capture_output=True, text=True, encoding="utf-8", timeout=120)
        if result.returncode:
            raise ValueError("local WordPress operation failed")
        return json.loads(result.stdout)

    prepared = {}
    for key, plan in plans.items():
        row = snapshot["pages"][key]
        raw = ref["candidate"] if key == "association" else row["content"]["raw"]
        if digest(raw) != plan["revision_sha256"] or row["status"] != "private":
            raise ValueError("source revision conflict")
        for placement in plan["placements"]:
            file = files[placement["sha256"]]
            name = file["name"]
            if Path(name).name != name or raw.count(placement["original"]) != 1:
                raise ValueError("image identity")
            data = (prep / name).read_bytes()
            mime = file["mime"]
            signature_ok = ((mime == "image/webp" and data[:4] == b"RIFF" and data[8:12] == b"WEBP")
                            or (mime == "image/png" and data.startswith(b"\x89PNG\r\n\x1a\n")))
            if sha256(data).hexdigest() != placement["sha256"] or len(data) > 20_000_000 or not signature_ok:
                raise ValueError("image integrity")
            original = placement["original"]
            uri = "data:" + mime + ";base64," + base64.b64encode(data).decode("ascii")
            tag, count = re.subn(r"""(?i)(\bsrc\s*=\s*)(["'])(.*?)\2""",
                                 lambda m: m[1] + m[2] + uri + m[2], original, count=1)
            if count != 1:
                raise ValueError("image source")
            tag = re.sub(r"""(?i)\s+(srcset|sizes)\s*=\s*(["'])(.*?)\2""", "", tag)
            tag = re.sub(r"\bwp-image-[0-9]+\b", "", tag)
            raw = raw.replace(original, tag)
        def image_attributes(match):
            attrs = json.loads(match[1]) if match[1] else {}
            attrs.pop("id", None)
            return "<!-- wp:image" + (" " + json.dumps(attrs, separators=(",", ":")) if attrs else "") + " -->"

        raw = re.sub(r"<!-- wp:image(?:\s+(\{[^<>]*\}))?\s*-->", image_attributes, raw)
        if re.search(r"<\s*(script|iframe|object|embed)\b|<\?php", raw, re.I):
            raise ValueError("active content requires review")
        identity = "drivehub-" + digest(str(plan["page_id"]))[:24]
        state = wp({"mode": "inspect", "key": identity})
        if state["id"]:
            raise ValueError("existing local copy requires reconciliation")
        prepared[key] = {"key": identity, "title": html.unescape(row["title"]["raw"]) +
                         " — copia privata locale", "content": raw, "sha256": digest(raw)}

    if args.plan_only:
        print(json.dumps({"copies_prepared": len(prepared), "local_writes": 0}))
        return
    protect = runpy.run_path(str(Path(__file__).with_name("staging-media-audit.py")))["protect"]
    journal = folder / ("local-private-copies-" + uuid4().hex)
    journal.mkdir()

    def record(event, **details):
        raw = json.dumps({"utc": datetime.now(timezone.utc).isoformat(), "event": event,
                          **details}, ensure_ascii=False).encode("utf-16-le")
        encrypted = protect(raw)
        if _unprotect_dpapi(encrypted).encode("utf-16-le") != raw:
            raise ValueError("journal protection")
        path = journal / (uuid4().hex + ".dpapi")
        with path.open("xb") as stream:
            stream.write(encrypted)
            stream.flush()
            os.fsync(stream.fileno())
        if path.read_bytes() != encrypted:
            raise ValueError("journal verification")

    record("preflight", copies={k: {"key": v["key"], "sha256": v["sha256"]}
                               for k, v in prepared.items()},
           note="Nuove pagine private con immagini incorporate. DriveHub locale non configurato.")
    created = {}
    for key, item in prepared.items():
        record("create_intent", key=key, sha256=item["sha256"])
        result = wp({"mode": "create", **item})
        if result["status"] != "private" or result["sha256"] != item["sha256"]:
            record("verification_failed", key=key, result=result)
            raise ValueError("local verification failed")
        check = wp({"mode": "inspect", "key": item["key"]})
        if check["id"] != result["id"] or check["sha256"] != item["sha256"]:
            raise ValueError("local reread failed")
        created[key] = result["id"]
        record("created_verified", key=key, **result)

    # Remap only links to the four copied pages, preserving unrelated links.
    by_id = {str(plans[k]["page_id"]): created[k] for k in created}
    by_slug = {snapshot["pages"][k]["slug"]: created[k] for k in created}
    for key, item in prepared.items():
        def link(match):
            url = urlsplit(html.unescape(match[3]))
            site = urlsplit(snapshot["target"])
            if url.netloc and url.netloc != site.netloc:
                return match[0]
            query_id = parse_qs(url.query).get("page_id", [""])[0]
            slug = url.path.removeprefix(site.path.rstrip("/") + "/").strip("/")
            local = by_id.get(query_id) or by_slug.get(slug)
            if not local:
                return match[0]
            return match[1] + match[2] + "?page_id=" + str(local) + (
                "#" + url.fragment if url.fragment else "") + match[2]

        updated = re.sub(r"""(?i)(\bhref\s*=\s*)(["'])(.*?)\2""", link, item["content"])
        if updated == item["content"]:
            continue
        record("link_update_intent", key=key, before=item["sha256"], after=digest(updated))
        result = wp({"mode": "update", "key": item["key"], "content": updated,
                     "sha256": digest(updated), "before_sha256": item["sha256"]})
        check = wp({"mode": "inspect", "key": item["key"]})
        if (result["status"] != "private" or result["sha256"] != digest(updated)
                or check["sha256"] != digest(updated)):
            raise ValueError("local link verification failed")
        record("links_verified", key=key, sha256=digest(updated))
    record("complete", created=created)
    print(json.dumps({"private_copies_verified": len(created), "drivehub_local": "unconfigured"}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        safe = {"private storage required", "source revision conflict", "image identity",
                "image integrity", "image source", "active content requires review",
                "existing local copy requires reconciliation", "local WordPress operation failed",
                "local verification failed", "local reread failed", "local link verification failed",
                "journal protection", "journal verification"}
        print("Operazione interrotta. Verificare il journal privato prima di riprovare.",
              str(error) if type(error) is ValueError and str(error) in safe else type(error).__name__)
        raise SystemExit(1) from None

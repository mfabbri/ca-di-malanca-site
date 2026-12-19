"""Transfer only a verified DriveHub staging package. Cleartext consent is required."""
import argparse
import ftplib
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import uuid

FILES = (
    "cdm-drivehub-rest/join.js",
    "cdm-drivehub-rest/middleware.js",
    "cdm-drivehub-rest/assets/admin.js",
    "cdm-drivehub-rest/assets/frontend.js",
    "cdm-drivehub-rest.php",
    "000-cdm-drivehub-config.php",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def listing(ftp, path):
    result = {}
    for name, facts in ftp.mlsd(path, facts=["type"]):
        if name in (".", "..") or facts.get("type") in ("cdir", "pdir"):
            continue
        if "/" in name or "\\" in name or name in result:
            raise RuntimeError("Invalid directory listing")
        result[name] = facts.get("type", "")
    return result


def read(ftp, path):
    data = io.BytesIO()
    ftp.retrbinary("RETR " + path, data.write)
    return data.getvalue()


def transfer(ftp, root, package, reference, audit):
    """All destinations must be absent. Never overwrite an existing file."""
    root = root.rstrip("/")
    if not root.startswith("/") or ".." in PurePosixPath(root).parts or "stag" not in root.lower():
        raise RuntimeError("Invalid staging root")
    manifest = json.loads((package / "manifest.json").read_text(encoding="utf-8"))
    if set(manifest) != set(FILES):
        raise RuntimeError("Unexpected package manifest")
    data = {name: (package / "mu-plugins" / name).read_bytes() for name in FILES}
    if any(digest(data[name]) != manifest[name] for name in FILES):
        raise RuntimeError("Package hash mismatch")

    def event(kind, **fields):
        audit.write(json.dumps({"event": kind, **fields}) + "\n")
        audit.flush()
        os.fsync(audit.fileno())

    ftp.cwd(root)
    if ftp.pwd().rstrip("/") != root:
        raise RuntimeError("Canonical root mismatch")
    top = listing(ftp, root)
    if any(top.get(n) != "dir" for n in ("wp-admin", "wp-includes", "wp-content")):
        raise RuntimeError("WordPress root not verified")
    content = root + "/wp-content"
    children = listing(ftp, content)
    if children.get("plugins") != "dir" or children.get("themes") != "dir":
        raise RuntimeError("Content layout not verified")
    if listing(ftp, content + "/themes").get("ca-di-malanca-child") != "dir":
        raise RuntimeError("Historical staging theme missing")
    plugin = content + "/plugins/drivehub"
    if listing(ftp, content + "/plugins").get("drivehub") != "dir":
        raise RuntimeError("DriveHub directory not verified")
    for name in ("drivehub.php", "assets/admin/admin.js", "assets/js/frontend.js"):
        if digest(read(ftp, plugin + "/" + name)) != digest((reference / name).read_bytes()):
            raise RuntimeError("Installed DriveHub differs from reviewed package")
    mu = content + "/mu-plugins"
    if "mu-plugins" in children and children["mu-plugins"] != "dir":
        raise RuntimeError("Unexpected mu-plugins type")
    existing = listing(ftp, mu) if "mu-plugins" in children else {}
    if any("cdm-drivehub" in name for name in existing):
        raise RuntimeError("Existing DriveHub adapter requires review")
    event("preflight_verified", root=root, hashes=manifest)
    dirs, written, temporary, rename_intents = [], [], {}, []

    def mkdir(path):
        event("mkdir_intent", path=path)
        ftp.mkd(path)
        dirs.append(path)
        event("mkdir_done", path=path)

    try:
        if "mu-plugins" not in children:
            mkdir(mu)
        helper = mu + "/cdm-drivehub-rest"
        mkdir(helper)
        mkdir(helper + "/assets")
        for name in FILES:
            dest = mu + "/" + name
            temp = helper + "/upload-" + uuid.uuid4().hex + (".php" if name.endswith(".php") else ".js")
            temporary[temp] = manifest[name]
            event("upload_intent", temporary=temp, destination=dest, sha256=manifest[name])
            ftp.storbinary("STOR " + temp, io.BytesIO(data[name]))
            if digest(read(ftp, temp)) != manifest[name]:
                raise RuntimeError("Temporary upload mismatch")
            # Recheck absence immediately before rename.
            parent, leaf = dest.rsplit("/", 1)
            if leaf in listing(ftp, parent):
                raise RuntimeError("Destination appeared during transfer")
            event("rename_intent", temporary=temp, destination=dest)
            rename_intents.append((dest, manifest[name]))
            ftp.rename(temp, dest)
            temporary.pop(temp)
            written.append((dest, manifest[name]))
            if digest(read(ftp, dest)) != manifest[name]:
                raise RuntimeError("Final upload mismatch")
            event("verified", destination=dest, sha256=manifest[name])
        event("complete", files=len(written))
    except Exception:
        # A failed rename may have succeeded server-side. Reconcile before deleting.
        event("rollback_required")
        for dest, expected in reversed(rename_intents):
            parent, leaf = dest.rsplit("/", 1)
            if listing(ftp, parent).get(leaf) == "file":
                if digest(read(ftp, dest)) != expected:
                    event("rollback_conflict", path=dest)
                    raise RuntimeError("Rollback conflict; manual review required")
                event("delete_intent", path=dest)
                ftp.delete(dest)
                event("deleted", path=dest)
        for temp, expected in temporary.items():
            parent, leaf = temp.rsplit("/", 1)
            if listing(ftp, parent).get(leaf) == "file":
                if digest(read(ftp, temp)) != expected:
                    event("rollback_conflict", path=temp)
                    raise RuntimeError("Temporary file requires manual review")
                ftp.delete(temp)
        for path in reversed(dirs):
            if not listing(ftp, path):
                ftp.rmd(path)
        event("rollback_complete")
        raise


def credentials(stream):
    # Input comes from the operator's dedicated DPAPI credential via stdin.
    fields = json.load(stream)
    host = fields.get("host", "")
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?", host):
        raise RuntimeError("Invalid FTP hostname")
    if not fields.get("user") or not fields.get("password"):
        raise RuntimeError("Missing FTP credentials")
    return host, fields["user"], fields["password"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("package", "reference", "audit"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--root", required=True)
    parser.add_argument("--credential-stdin", action="store_true", required=True)
    parser.add_argument("--authorized-cleartext-ftp", action="store_true", required=True)
    args = parser.parse_args()
    host, user, password = credentials(sys.stdin)
    with args.audit.open("x", encoding="utf-8") as audit, ftplib.FTP(timeout=30) as ftp:
        ftp.set_debuglevel(0)
        ftp.connect(host, 21)
        ftp.login(user, password)
        password = None
        transfer(ftp, args.root, args.package, args.reference, audit)
    print("Staging files transferred and verified.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Transfer failed: " + type(error).__name__, file=sys.stderr)
        sys.exit(1)

"""Prepare private copies of the reviewed DriveHub 1.11.10 bundles offline."""
import argparse
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JOIN = (ROOT / "wp-content/mu-plugins/cdm-drivehub-rest/join.js").read_text(
    encoding="utf-8"
).strip()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def replace_once(data, old, new):
    if data.count(old) != 1:
        raise ValueError("Bundle anchor missing or ambiguous")
    return data.replace(old, new, 1)


def patch(admin, frontend):
    join = JOIN.encode()
    frontend = replace_once(
        frontend, b"const n=Nd+e;return Os(()=>fetch(n,",
        b"const n=" + join + b"(Nd,e);return Os(()=>fetch(n,"
    )
    for route in (b"/files/upload", b"/files/upload-session", b"/files/upload-complete"):
        old = b't+"' + route + b'"'
        admin = replace_once(admin, old, join + b'(t,"' + route + b'")')
    return admin, frontend


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--admin-sha256", required=True)
    parser.add_argument("--frontend-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output == ROOT or ROOT in output.parents or output.exists():
        parser.error("Output must be a new directory outside the checkout")
    admin = (args.package / "assets/admin/admin.js").read_bytes()
    frontend = (args.package / "assets/js/frontend.js").read_bytes()
    if digest(admin) != args.admin_sha256 or digest(frontend) != args.frontend_sha256:
        parser.error("Input digest mismatch")
    admin, frontend = patch(admin, frontend)
    output.mkdir(parents=True, exist_ok=False)
    for name, data in (("admin.js", admin), ("frontend.js", frontend)):
        with (output / name).open("xb") as file:
            file.write(data)
        print(f"{name} {digest(data)}")


if __name__ == "__main__":
    main()

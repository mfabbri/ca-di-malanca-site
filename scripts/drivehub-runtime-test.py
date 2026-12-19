"""Run a scoped local WP-CLI DriveHub runtime test. Requires explicit authorization."""
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
WP_ROOT = Path(r"D:\xampp\htdocs\ca-di-malanca")
PHP = Path(r"D:\xampp\php\php.exe")
WP = Path(r"D:\tools\wp-cli\wp-cli.phar")


def main():
    if sys.argv[1:] != ["--authorized-local-runtime"]:
        raise SystemExit("Explicit local runtime authorization required.")
    index = json.loads(Path(os.environ["CDM_SESSION_INDEX"]).read_text(encoding="utf-8-sig"))
    private = Path(index["drivehub_trial"]["directory"]) / ("local-runtime-" + uuid.uuid4().hex)
    private.mkdir()
    env = os.environ.copy()
    env["PATH"] = str(PHP.parent.parent / "mysql/bin") + os.pathsep + env["PATH"]
    env["CDM_DH_STATE"] = str(private / "state.bin")
    base = [str(PHP), str(WP), "--path=" + str(WP_ROOT),
            "--require=" + str(ROOT / "tests/drivehub-runtime-bootstrap.php"), "--skip-themes"]

    def run(label, args, extra=None):
        result = subprocess.run(base + args, env={**env, **(extra or {})},
                                capture_output=True, text=True, errors="replace")
        # Keep potentially sensitive diagnostic output outside the checkout.
        (private / (label + ".log")).write_text(result.stdout + result.stderr, encoding="utf-8")
        for line in result.stdout.splitlines():
            if line.startswith("PASS "):
                print(line, flush=True)
        if result.returncode:
            raise RuntimeError(label + " failed")
        print(label + " OK", flush=True)
        return result.stdout.strip()

    host = run("host-check", ["--skip-plugins", "config", "get", "DB_HOST", "--quiet"])
    import re
    if not re.fullmatch(r"(localhost|127\.0\.0\.1|\[::1\])(:[0-9]+)?", host):
        raise SystemExit("Database host is not loopback. No activation performed.")
    local = run("url-check", ["--skip-plugins", "eval",
        "echo (preg_match('~^https?://(localhost|127\\.0\\.0\\.1)(:[0-9]+)?(/|$)~', home_url('/')) && "
        "preg_match('~^https?://(localhost|127\\.0\\.0\\.1)(:[0-9]+)?(/|$)~', site_url('/'))) ? 'local' : 'blocked';"])
    if local != "local":
        raise SystemExit("WordPress URL is not loopback. No activation performed.")
    run("snapshot", ["--skip-plugins", "eval-file", str(ROOT / "tests/drivehub-runtime-state.php")],
        {"CDM_DH_STATE_MODE": "snapshot"})
    run("database-backup", ["--skip-plugins", "db", "export", str(private / "before.sql"), "--quiet"])
    if not (private / "before.sql").is_file() or (private / "before.sql").stat().st_size == 0:
        raise SystemExit("Database backup not verified. No activation performed.")
    attempted = False
    failure = None
    try:
        attempted = True
        run("activate", ["--skip-plugins", "plugin", "activate", "drivehub"])
        check = ["eval-file", str(ROOT / "tests/drivehub-runtime-check.php")]
        run("local-runtime", check)
        for context in ("admin", "frontend"):
            run("stage-" + context, check, {"CDM_DH_RUNTIME_STAGE": "1", "CDM_DH_RUNTIME_CONTEXT": context})
    except RuntimeError as error:
        failure = error
    finally:
        if attempted:
            try:
                run("deactivate", ["plugin", "deactivate", "drivehub"])
            except RuntimeError:
                run("deactivate-fallback", ["--skip-plugins", "plugin", "deactivate", "drivehub"])
            run("restore", ["--skip-plugins", "eval-file", str(ROOT / "tests/drivehub-runtime-state.php")],
                {"CDM_DH_STATE_MODE": "restore"})
    if failure:
        raise SystemExit(str(failure) + ". Private diagnostic backup retained.")
    print("Local runtime test finished. Private backup retained.", flush=True)


if __name__ == "__main__":
    main()

import io
import json
import posixpath
import runpy
import tempfile
import unittest
from pathlib import Path

M = runpy.run_path("scripts/drivehub-staging-transfer.py")


class FakeFTP:
    def __init__(self, fail=False):
        self.root = "/staging"
        self.dirs = {self.root}
        self.files = {}
        self.fail = fail
        self.cwd(self.root)

    def cwd(self, path):
        if path not in self.dirs:
            raise RuntimeError("missing directory")
        self.current = path

    def pwd(self):
        return self.current

    def mlsd(self, path, facts=None):
        if path not in self.dirs:
            raise RuntimeError("missing directory")
        return [(posixpath.basename(p), {"type": kind})
                for paths, kind in ((self.dirs, "dir"), (self.files, "file"))
                for p in paths if posixpath.dirname(p) == path]

    def mkd(self, path):
        assert path not in self.dirs and posixpath.dirname(path) in self.dirs
        self.dirs.add(path)

    def rmd(self, path):
        assert not self.mlsd(path)
        self.dirs.remove(path)

    def storbinary(self, command, stream):
        self.files[command[5:]] = stream.read()

    def retrbinary(self, command, callback):
        callback(self.files[command[5:]])

    def rename(self, old, new):
        if self.fail and new.endswith("middleware.js"):
            raise RuntimeError("simulated failure")
        assert new not in self.files
        self.files[new] = self.files.pop(old)

    def delete(self, path):
        del self.files[path]


class TransferTest(unittest.TestCase):
    def exercise(self, fail):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package, reference = root / "package", root / "reference"
            ftp = FakeFTP(fail)
            for name in ("wp-admin", "wp-includes", "wp-content", "wp-content/plugins",
                         "wp-content/themes", "wp-content/themes/ca-di-malanca-child",
                         "wp-content/plugins/drivehub"):
                ftp.dirs.add(ftp.root + "/" + name)
            for name in ("drivehub.php", "assets/admin/admin.js", "assets/js/frontend.js"):
                p = reference / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b"reference")
                ftp.files[ftp.root + "/wp-content/plugins/drivehub/" + name] = b"reference"
            manifest = {}
            for name in M["FILES"]:
                p = package / "mu-plugins" / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(name.encode())
                manifest[name] = M["digest"](name.encode())
            (package / "manifest.json").write_text(json.dumps(manifest))
            before = ftp.files.copy()
            with (root / "audit").open("w") as audit:
                if fail:
                    with self.assertRaises(RuntimeError):
                        M["transfer"](ftp, ftp.root, package, reference, audit)
                    self.assertEqual(ftp.files, before)
                else:
                    M["transfer"](ftp, ftp.root, package, reference, audit)
                    self.assertEqual(len(ftp.files) - len(before), len(M["FILES"]))

    def test_success(self):
        self.exercise(False)

    def test_rollback(self):
        self.exercise(True)

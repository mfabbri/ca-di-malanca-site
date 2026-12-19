import runpy
import unittest

PREPARE = runpy.run_path("scripts/drivehub-prepare.py")


class PrepareTests(unittest.TestCase):
    def test_patch_only_reviewed_anchors(self):
        admin = b't+"/files/upload";t+"/files/upload-session";t+"/files/upload-complete"'
        frontend = b"const n=Nd+e;return Os(()=>fetch(n,"
        a, f = PREPARE["patch"](admin, frontend)
        self.assertIn(b'(t,"/files/upload")', a)
        self.assertIn(b"(Nd,e);return Os", f)
        self.assertIn(b"searchParams", a)

    def test_missing_or_duplicate_anchor_rejected(self):
        with self.assertRaises(ValueError):
            PREPARE["patch"](b"", b"")
        with self.assertRaises(ValueError):
            PREPARE["replace_once"](b"xx", b"x", b"y")


if __name__ == "__main__":
    unittest.main()

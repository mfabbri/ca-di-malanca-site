import unittest
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from camalanca.link_verification import Document, inside, verify


class LinkVerificationTests(unittest.TestCase):
    base = "https://example.org/staging"
    home = base + "/"
    history = base + "/proposta-storia/"

    def test_slug_404_and_wrong_page_are_not_skipped(self):
        responses = {
            self.home: (200, self.home, '<body class="page-id-1"><a href="/staging/proposta-storia/">Storia</a>'),
            self.history: (404, self.history, "Not found"),
        }
        result = verify(self.base, {self.home: 1}, lambda url, _: responses[url])
        self.assertEqual(result[0][2], "http_error_or_redirect")
        responses[self.history] = (200, self.history, "<h1>404</h1>")
        self.assertEqual(verify(self.base, {self.home: 1}, lambda url, _: responses[url])[0][2],
                         "identity_unverified")

    def test_anchor_and_redirect(self):
        html = '<body class="page-id-1"><div id="memoria"></div><a href="#memoria">A</a><a href="#missing">B</a><a href="/staging/old/">C</a>'
        def get(url, _):
            return (200, self.home, html)
        statuses = [r[2] for r in verify(self.base, {self.home: 1}, get)]
        self.assertEqual(statuses, ["ok", "missing_anchor", "redirect_unverified"])

    def test_scope_and_identity(self):
        self.assertFalse(inside("https://example.org/staging-other/", self.base))
        self.assertFalse(inside("https://evil.example/staging/", self.base))
        self.assertEqual(Document('<body class="page-id-42">').page_ids, {"42"})

    def test_missing_navigation_and_login_do_not_pass(self):
        html = '<body class="page-id-1"><a href="">Vuoto</a><area href="/staging/old/">'
        def get(url, _):
            if url == self.home:
                return 200, url, html
            return 200, url, '<body class="page-id-1"><input type="password">'
        statuses = [r[2] for r in verify(self.base, {self.home: 1}, get,
                                         {self.home: [self.history]})]
        self.assertEqual(statuses, ["navigation_incomplete", "empty_link", "login_required"])

    def test_redirected_source_and_soft_404(self):
        def get(url, _):
            return 200, self.home, '<body class="page-id-1"><a href="#">A</a>'
        self.assertEqual(verify(self.base, {self.history: 1}, get)[0][2], "source_unverified")
        def soft(url, _):
            if url == self.home:
                return 200, url, '<body class="page-id-1"><a href="' + self.history + '">A</a>'
            return 200, url, '<body class="error404">'
        self.assertEqual(verify(self.base, {self.home: 1}, soft)[0][2], "soft_404")

    def test_cli_snapshot_fails_without_exposing_query_secrets(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            target = self.history + "?nonce=secret"
            (p / "home.html").write_text(
                '<body class="page-id-1"><nav><a href="' + target + '">Storia</a></nav>',
                encoding="utf-8")
            (p / "error.html").write_text("Not found", encoding="utf-8")
            for name, obj in {
                "pages": {self.home: 1},
                "navigation": {self.home: [target]},
                "snapshots": {
                    self.home: {"status": 200, "final": self.home, "html": "home.html"},
                    target: {"status": 404, "final": target, "html": "error.html"},
                },
            }.items():
                (p / (name + ".json")).write_text(json.dumps(obj), encoding="utf-8")
            env = dict(os.environ, PYTHONPATH=str(root / "src"))
            result = subprocess.run(
                [sys.executable, str(root / "scripts/agent-tools/check-page-links.py"),
                 "--base", self.base, "--pages", str(p / "pages.json"),
                 "--navigation", str(p / "navigation.json"), "--snapshots", str(p / "snapshots.json")],
                capture_output=True, text=True, env=env, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("http_error_or_redirect", result.stdout)
            self.assertNotIn("secret", result.stdout)

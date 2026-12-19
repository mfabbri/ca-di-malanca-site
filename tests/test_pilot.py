import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from camalanca.cli import main
from camalanca.client import ClientError
from camalanca.pilot import pilot_readiness
from camalanca.release import release_manifest


class PilotTest(unittest.TestCase):
    def setUp(self):
        self.manifest = {
            "source_id": "pilot.fixture", "slug": "pilot", "staging_target": "https://stage.example.test",
            "production_target": "https://www.example.test", "revision": "r1", "content_sha256": "a" * 64,
            "source_commit": "b" * 40, "renderer_version": "1", "theme_version": "1",
            "media": [], "parent": None, "links": [],
        }
        self.review = {"source_id": "pilot.fixture", "revision": "r1",
                       "manifest_sha256": release_manifest(self.manifest)["manifest_sha256"],
                       "reviews": {key: {"reviewer": "reviewer", "evidence": "fixture-1"}
                                   for key in ("texts", "sources", "media_rights", "mobile")}}

    def test_review_is_bound_to_manifest_and_never_approves_publication(self):
        self.assertEqual(pilot_readiness(self.manifest, self.review)["publication"],
                         "requires_separate_approval")
        for change in ({"revision": "r2"}, {"manifest_sha256": "0" * 64},
                       {"reviews": {}}, {"source_id": "other"}):
            with self.subTest(change=change), self.assertRaises(ClientError):
                pilot_readiness(self.manifest, dict(self.review, **change))
        self.review["reviews"]["mobile"]["evidence"] = ""
        with self.assertRaises(ClientError):
            pilot_readiness(self.manifest, self.review)

    def test_cli_is_offline(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "manifest.json").write_text(json.dumps(self.manifest), encoding="utf-8")
            (root / "review.json").write_text(json.dumps(self.review), encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main(["pilot-check", str(root / "manifest.json"), "--review", str(root / "review.json")])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output.getvalue())["mode"], "offline")

    def test_each_media_requires_hash_bound_rights_evidence(self):
        manifest = dict(self.manifest, media=[{"source_id": "photo", "sha256": "c" * 64,
                        "staging_id": 5, "alt": "Sala", "caption": "", "rights": "reviewed", "source": "fixture"}])
        review = dict(self.review, manifest_sha256=release_manifest(manifest)["manifest_sha256"])
        with self.assertRaises(ClientError):
            pilot_readiness(manifest, review)
        evidence = {"sha256": "c" * 64, "reviewer": "reviewer", "evidence": "rights-1"}
        review["media_reviews"] = {"photo": evidence}
        self.assertEqual(pilot_readiness(manifest, review)["review_references"], "consistent")
        for invalid in (dict(evidence, sha256="d" * 64), dict(evidence, evidence="")):
            with self.assertRaises(ClientError):
                pilot_readiness(manifest, dict(review, media_reviews={"photo": invalid}))


if __name__ == "__main__":
    unittest.main()

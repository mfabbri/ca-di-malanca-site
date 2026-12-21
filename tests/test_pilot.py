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
import test_references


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

    def test_mobile_checks_bind_passes_to_review(self):
        check = {"width": 375, "overflow": "pass", "navigation": "pass",
                 "media": "pass", "evidence": "mobile-1"}
        result = pilot_readiness(self.manifest, dict(self.review, mobile_checks=[check]))
        self.assertEqual(result["mobile_widths_reviewed"], [375])
        for checks in ([dict(check, media="fail")], [check, check],
                       [dict(check, width=True)], [dict(check, evidence="")]):
            with self.subTest(checks=checks), self.assertRaises(ClientError):
                pilot_readiness(self.manifest, dict(self.review, mobile_checks=checks))

    def test_strict_mobile_review_requires_device_evidence(self):
        with self.assertRaises(ClientError):
            pilot_readiness(self.manifest, self.review, require_mobile=True)
        check = {"width": 390, "overflow": "pass", "navigation": "pass",
                 "media": "pass", "evidence": "device-1"}
        result = pilot_readiness(self.manifest, dict(self.review, mobile_checks=[check]), require_mobile=True)
        self.assertEqual(result["mobile_widths_reviewed"], [390])

    def test_drivehub_reviews_match_each_module(self):
        module = {"source_id": "gallery", "staging_id": 7, "production_id": 81,
                  "sha256": "c" * 64, "rights": "reviewed", "source": "archive",
                  "access_evidence": "access", "recovery_evidence": "restore"}
        manifest = dict(self.manifest, drivehub=[module])
        review = dict(self.review, manifest_sha256=release_manifest(manifest)["manifest_sha256"])
        evidence = {"sha256": "c" * 64, "reviewer": "reviewer", "evidence": "rights-1"}
        with self.assertRaises(ClientError):
            pilot_readiness(manifest, review)
        for invalid in ({}, {"other": evidence}, {"gallery": dict(evidence, sha256="d" * 64)},
                        {"gallery": dict(evidence, evidence="")}, {"gallery": evidence, "extra": evidence}):
            with self.subTest(invalid=invalid), self.assertRaises(ClientError):
                pilot_readiness(manifest, dict(review, drivehub_reviews=invalid))
        result = pilot_readiness(manifest, dict(review, drivehub_reviews={"gallery": evidence}))
        self.assertEqual(result["drivehub_reviews_count"], 1)

    def test_unexpected_drivehub_review_is_rejected(self):
        with self.assertRaises(ClientError):
            pilot_readiness(self.manifest, dict(self.review, drivehub_reviews={"extra": {}}))

    def test_drivehub_reviews_are_bound_to_current_manifest(self):
        module = {"source_id": "gallery", "staging_id": 7, "production_id": 81,
                  "sha256": "c" * 64, "rights": "reviewed", "source": "archive",
                  "access_evidence": "access", "recovery_evidence": "restore"}
        manifest = dict(self.manifest, drivehub=[module])
        review = dict(self.review, manifest_sha256=release_manifest(manifest)["manifest_sha256"],
                      drivehub_reviews={"gallery": {"sha256": "c" * 64, "reviewer": "reviewer",
                                                    "evidence": "rights-1"}})
        pilot_readiness(manifest, review)
        with self.assertRaises(ClientError):
            pilot_readiness(dict(manifest, drivehub=[dict(module, production_id=82)]), review)

    def test_publish_check_can_require_pilot_review(self):
        fixture = test_references.ReferenceTest()
        fixture.setUp()
        f = fixture
        review = dict(self.review, source_id=f.manifest["source_id"], revision=f.manifest["revision"],
                      manifest_sha256=f.approval["manifest_sha256"],
                      mobile_checks=[{"width": 375, "overflow": "pass", "navigation": "pass",
                                      "media": "pass", "evidence": "mobile-1"}],
                      media_reviews={"photo": {"sha256": "b" * 64, "reviewer": "reviewer", "evidence": "rights"}})
        draft = {"target": f.production["target"], "source_id": "exhibit", "id": 30,
                 "status": "draft", "revision": "prod-r1", "content_sha256": f.render()["content_sha256"]}
        approval = {k: v for k, v in draft.items() if k != "status"}
        approval.update(manifest_sha256=f.approval["manifest_sha256"], approver="reviewer")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("manifest", "staging", "production", "approval", "links"):
                (root / (name + ".json")).write_text(json.dumps(getattr(f, name)), encoding="utf-8")
            for name, value in (("draft", draft), ("publication-approval", approval), ("pilot-review", review)):
                (root / (name + ".json")).write_text(json.dumps(value), encoding="utf-8")
            (root / "content.html").write_bytes(f.content.encode())
            args = ["publish-check", str(root / "manifest.json")]
            for name in ("staging", "production", "approval", "links", "draft", "publication-approval", "pilot-review"):
                args.extend(["--" + name, str(root / (name + ".json"))])
            args.extend(["--content", str(root / "content.html")])
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(args), 0)
            self.assertEqual(json.loads(output.getvalue())["data"]["pilot"]["review_references"], "consistent")
            without_mobile = {key: value for key, value in review.items() if key != "mobile_checks"}
            (root / "pilot-review.json").write_text(json.dumps(without_mobile), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertNotEqual(main(args), 0)
            (root / "pilot-review.json").write_text(json.dumps(dict(review, revision="stale")), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertNotEqual(main(args), 0)


if __name__ == "__main__":
    unittest.main()

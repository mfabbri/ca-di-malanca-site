import contextlib
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest

from camalanca.cli import main
from camalanca.client import ClientError
from camalanca.release import plan_promotion, release_manifest


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.manifest = {
            "source_id": "exhibit.1", "slug": "mostra", "staging_target": "https://stage.example.test",
            "production_target": "https://www.example.test", "revision": "rev-12",
            "content_sha256": "a" * 64, "source_commit": "b" * 40,
            "renderer_version": "1.0", "theme_version": "1.1",
            "parent": "home", "links": ["visit"],
            "media": [{"source_id": "photo.1", "sha256": "c" * 64, "staging_id": 7,
                       "alt": "Sala", "caption": "", "rights": "reviewed", "source": "fixture"}],
        }
        self.staging = {"target": self.manifest["staging_target"], "source_id": "exhibit.1",
                        "revision": "rev-12", "content_sha256": "a" * 64}
        self.production = {"target": self.manifest["production_target"], "pages": [
            {"source_id": "home", "id": 10, "slug": "home", "status": "publish"},
            {"source_id": "visit", "id": 11, "slug": "visit", "status": "publish"}],
            "media": [{"source_id": "photo.1", "id": 20, "sha256": "c" * 64,
                       "url": "https://www.example.test/uploads/photo.jpg"}]}
        self.approval = {"manifest_sha256": release_manifest(self.manifest)["manifest_sha256"],
                         "revision": "rev-12", "target": self.production["target"], "approver": "reviewer"}

    def test_plan_remaps_without_writes(self):
        result = plan_promotion(self.manifest, self.staging, self.production, self.approval)
        self.assertEqual((result["action"], result["parent_id"], result["links"]),
                         ("create_draft", 10, {"home": 10, "visit": 11}))
        self.assertEqual(result["media"][0]["production_id"], 20)
        self.assertEqual(result["media"][0]["staging_id"], 7)
        self.assertEqual(len(result["plan_sha256"]), 64)

    def test_media_must_belong_to_target_installation(self):
        manifest = dict(self.manifest, production_target="https://www.example.test/site")
        production = dict(self.production, target=manifest["production_target"],
                          media=[dict(self.production["media"][0], url="https://www.example.test/site/uploads/photo.jpg")])
        approval = dict(self.approval, target=production["target"],
                        manifest_sha256=release_manifest(manifest)["manifest_sha256"])
        plan_promotion(manifest, self.staging, production, approval)
        for url in ("https://www.example.test/other/photo.jpg", "https://www.example.test/site-other/photo.jpg"):
            with self.subTest(url=url), self.assertRaises(ClientError):
                plan_promotion(manifest, self.staging, dict(production, media=[dict(production["media"][0], url=url)]), approval)

    def test_media_urls_cannot_map_to_multiple_identities(self):
        other = dict(self.production["media"][0], source_id="other", id=21)
        with self.assertRaises(ClientError):
            plan_promotion(self.manifest, self.staging,
                           dict(self.production, media=self.production["media"] + [other]), self.approval)

    def test_reject_drift_conflicts_and_unresolved_references(self):
        cases = []
        staging = dict(self.staging, revision="rev-13")
        cases.append((staging, self.production, self.approval))
        cases.append((self.staging, self.production, dict(self.approval, manifest_sha256="0" * 64)))
        for mutate in (
            lambda p: p.update(target="https://other.example.test"),
            lambda p: p["pages"].pop(),
            lambda p: p["pages"][0].update(status="draft"),
            lambda p: p["pages"].append({"source_id": "exhibit.1", "id": 12, "slug": "mostra", "status": "draft"}),
            lambda p: p["pages"].append({"source_id": None, "id": 12, "slug": "mostra", "status": "publish"}),
            lambda p: p["media"].clear(),
            lambda p: p["media"][0].update(sha256="0" * 64),
            lambda p: p["media"][0].update(url="https://stage.example.test/photo.jpg"),
        ):
            production = copy.deepcopy(self.production)
            mutate(production)
            cases.append((self.staging, production, self.approval))
        for staging, production, approval in cases:
            with self.subTest(production=production, staging=staging):
                with self.assertRaises(ClientError):
                    plan_promotion(self.manifest, staging, production, approval)

    def test_manifest_validation_and_cli(self):
        for change in ({"production_target": self.manifest["staging_target"]},
                       {"production_target": "https://stage.example.test:443"},
                       {"source_commit": "short"}, {"links": ["home", "home"]},
                       {"parent": "exhibit.1"}, {"content_sha256": "bad"}):
            with self.assertRaises(ClientError):
                release_manifest(dict(self.manifest, **change))
        with self.assertRaises(ClientError):
            plan_promotion(self.manifest, self.staging, self.production, dict(self.approval, approver="   "))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("manifest", "staging", "production", "approval"):
                (root / (name + ".json")).write_text(json.dumps(getattr(self, name)), encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main(["promote-plan", str(root / "manifest.json"),
                             "--staging", str(root / "staging.json"),
                             "--production", str(root / "production.json"),
                             "--approval", str(root / "approval.json"), "--dry-run"])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output.getvalue())["data"]["action"], "create_draft")


if __name__ == "__main__":
    unittest.main()

import contextlib
from copy import deepcopy
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
import unittest

import test_references
from camalanca.cli import main
from camalanca.client import ClientError
from camalanca.frozen_release import check_frozen_release, freeze_release
from camalanca.references import publication_check, rewrite_images, rewrite_release
from camalanca.release import release_manifest


class FrozenReleaseTest(unittest.TestCase):
    def setUp(self):
        self.f = test_references.ReferenceTest()
        self.f.setUp()
        f = self.f
        self.bundle = dict(manifest=f.manifest, staging=f.staging, production=f.production,
                           approval=f.approval, content=f.content, links=f.links)

    def test_freeze_is_detached_and_requires_external_pin(self):
        package = freeze_release(self.bundle)
        pin = package["sha256"]
        result = check_frozen_release(package, pin, self.f.staging, self.f.production)
        self.assertFalse(result["write_authorized"])
        self.bundle["manifest"]["revision"] = "changed"
        self.assertEqual(package["bundle"]["manifest"]["revision"], "r1")
        with self.assertRaises(ClientError):
            check_frozen_release(package, "0" * 64, self.f.staging, self.f.production)

    def test_tampering_and_observation_drift_are_rejected(self):
        package = freeze_release(self.bundle)
        for field in ("plan_sha256", "rendered_sha256", "sha256"):
            altered = dict(package, **{field: "0" * 64})
            with self.subTest(field=field), self.assertRaises(ClientError):
                check_frozen_release(altered, package["sha256"], self.f.staging, self.f.production)
        altered = deepcopy(package)
        altered["bundle"]["content"] += "changed"
        with self.assertRaises(ClientError):
            check_frozen_release(altered, package["sha256"], self.f.staging, self.f.production)
        for stage, prod in ((dict(self.f.staging, revision="r2"), self.f.production),
                            (self.f.staging, dict(self.f.production, pages=[]))):
            with self.assertRaises(ClientError):
                check_frozen_release(package, package["sha256"], stage, prod)

    def test_block_attribute_staging_reference_is_rejected(self):
        f = self.f
        content = f.content + '\n<!-- wp:custom/card {"url":"https://stage.example.test/private"} /-->'
        manifest = dict(f.manifest, content_sha256=sha256(content.encode()).hexdigest())
        staging = dict(f.staging, content_sha256=manifest["content_sha256"])
        approval = dict(f.approval, manifest_sha256=release_manifest(manifest)["manifest_sha256"])
        with self.assertRaises(ClientError):
            rewrite_release(manifest, staging, f.production, approval, content, f.links)

    def test_drivehub_shortcode_cannot_cross_environments(self):
        f = self.f
        for shortcode in ('[drivehub id="7"]', '[DRIVEHUB id="7"]', '&#91;drivehub id="7"]'):
            with self.subTest(shortcode=shortcode):
                content = f.content + '\n<!-- wp:shortcode -->' + shortcode + '<!-- /wp:shortcode -->'
                manifest = dict(f.manifest, content_sha256=sha256(content.encode()).hexdigest())
                staging = dict(f.staging, content_sha256=manifest["content_sha256"])
                approval = dict(f.approval, manifest_sha256=release_manifest(manifest)["manifest_sha256"])
                with self.assertRaisesRegex(ClientError, "DriveHub"):
                    rewrite_release(manifest, staging, f.production, approval, content, f.links)
        self.assertIn("wp-image-20", f.render()["content"])

    def test_uppercase_staging_url_in_block_attributes_is_rejected(self):
        f = self.f
        content = f.content + '\n<!-- wp:custom/card {"url":"HTTPS://stage.example.test/private"} /-->'
        manifest = dict(f.manifest, content_sha256=sha256(content.encode()).hexdigest())
        staging = dict(f.staging, content_sha256=manifest["content_sha256"])
        approval = dict(f.approval, manifest_sha256=release_manifest(manifest)["manifest_sha256"])
        with self.assertRaisesRegex(ClientError, "attributi del blocco"):
            rewrite_release(manifest, staging, f.production, approval, content, f.links)

    def test_frozen_check_rejects_float_ids_even_when_numerically_equal(self):
        package = freeze_release(self.bundle)
        production = deepcopy(self.f.production)
        production["pages"][0]["id"] = float(production["pages"][0]["id"])
        self.assertEqual(production, self.f.production)
        with self.assertRaises(ClientError):
            check_frozen_release(package, package["sha256"], self.f.staging, production)
        production = deepcopy(self.f.production)
        production["media"][0]["id"] = float(production["media"][0]["id"])
        with self.assertRaises(ClientError):
            check_frozen_release(package, package["sha256"], self.f.staging, production)

    def test_one_media_id_cannot_have_different_source_urls(self):
        f = self.f
        image = f.content[f.content.index('<!-- wp:image'):]
        content = f.content + "\n" + image.replace("photo.jpg", "other.jpg")
        manifest = dict(f.manifest, content_sha256=sha256(content.encode()).hexdigest())
        mappings = [{"source_id": "photo", "staging_id": 7, "production_id": 20,
                     "production_url": "https://www.example.test/uploads/photo.jpg"}]
        with self.assertRaises(ClientError):
            rewrite_images(content, manifest, mappings)
        content = f.content + "\n" + image
        manifest["content_sha256"] = sha256(content.encode()).hexdigest()
        self.assertIn("wp-image-20", rewrite_images(content, manifest, mappings))

    def test_publication_requires_observed_parent(self):
        f = self.f
        manifest = dict(f.manifest, parent="visit")
        approval = dict(f.approval, manifest_sha256=release_manifest(manifest)["manifest_sha256"])
        rendered = rewrite_release(manifest, f.staging, f.production, approval, f.content, f.links)
        draft = dict(target=f.production["target"], source_id=manifest["source_id"], id=30,
                     status="draft", revision="prod-1", content_sha256=rendered["content_sha256"])
        consent = {k: v for k, v in draft.items() if k != "status"}
        consent.update(manifest_sha256=approval["manifest_sha256"], approver="reviewer")
        args = (manifest, f.staging, f.production, approval, f.content, f.links)
        with self.assertRaises(ClientError):
            publication_check(*args, draft, consent)
        with self.assertRaises(ClientError):
            publication_check(*args, dict(draft, parent_id=10), consent)
        publication_check(*args, dict(draft, parent_id=12), consent)

    def test_cli_freeze_and_check(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, value in (("bundle", self.bundle), ("staging", self.f.staging),
                                ("production", self.f.production)):
                (root / (name + ".json")).write_text(json.dumps(value), encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(["release-freeze", str(root / "bundle.json")]), 0)
            package = json.loads(output.getvalue())["data"]
            (root / "package.json").write_text(output.getvalue(), encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(["release-frozen-check", str(root / "package.json"),
                                       "--sha256", package["sha256"],
                                       "--staging", str(root / "staging.json"),
                                       "--production", str(root / "production.json")]), 0)
            self.assertEqual(json.loads(output.getvalue())["data"]["state"], "consistent")

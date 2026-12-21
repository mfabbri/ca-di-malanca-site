from copy import deepcopy
from hashlib import sha256
import unittest

import test_references
from camalanca.client import ClientError
from camalanca.frozen_release import check_frozen_release, freeze_release
from camalanca.publication_apply import rehearse_release
from camalanca.references import reconcile_promotion, rewrite_release
from camalanca.release import plan_promotion, release_manifest


class DriveHubReleaseTest(unittest.TestCase):
    def setUp(self):
        f = test_references.ReferenceTest()
        f.setUp()
        self.content = f.content + '\n<!-- wp:shortcode -->[drivehub id="7"]<!-- /wp:shortcode -->'
        self.module = {"source_id": "gallery", "staging_id": 7, "production_id": 81,
                       "sha256": "d" * 64, "rights": "review-1", "source": "archive-1",
                       "access_evidence": "access-1", "recovery_evidence": "restore-1"}
        self.manifest = dict(f.manifest, content_sha256=sha256(self.content.encode()).hexdigest(),
                             drivehub=[self.module])
        self.staging = dict(f.staging, content_sha256=self.manifest["content_sha256"])
        self.production = dict(f.production, drivehub=[
            {"source_id": "gallery", "id": 81, "sha256": "d" * 64, "status": "active",
             "access_evidence": "access-1", "recovery_evidence": "restore-1"}])
        self.approval = dict(f.approval, manifest_sha256=release_manifest(self.manifest)["manifest_sha256"])
        self.links = f.links

    def args(self):
        return (self.manifest, self.staging, self.production, self.approval, self.content, self.links)

    def test_rewrites_verified_module_and_freezes(self):
        result = rewrite_release(*self.args())
        self.assertIn('[drivehub id="81"]', result["content"])
        self.assertNotIn('[drivehub id="7"]', result["content"])
        bundle = dict(zip(("manifest", "staging", "production", "approval", "content", "links"), self.args()))
        package = freeze_release(bundle)
        self.assertFalse(check_frozen_release(package, package["sha256"],
                                              self.staging, self.production)["write_authorized"])
        self.assertEqual(reconcile_promotion(self.manifest, self.staging, self.production, self.production,
                                             self.approval, self.content, self.links, None)["state"],
                         "not_applied")

    def test_missing_or_changed_evidence_blocks(self):
        for field, value in (("id", 7), ("sha256", "e" * 64), ("status", "inactive"),
                             ("access_evidence", "other"), ("recovery_evidence", "other")):
            inventory = deepcopy(self.production)
            inventory["drivehub"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ClientError):
                plan_promotion(self.manifest, self.staging, inventory, self.approval)

    def test_release_simulation_and_frozen_inventory_drift(self):
        rendered = rewrite_release(*self.args())
        draft = {"target": self.production["target"], "source_id": self.manifest["source_id"],
                 "id": 21, "status": "draft", "revision": "simulated-1", "parent_id": 0,
                 "content_sha256": rendered["content_sha256"]}
        approval = {k: v for k, v in draft.items() if k not in ("status", "parent_id")}
        approval.update(manifest_sha256=self.approval["manifest_sha256"], approver="reviewer")
        bundle = dict(zip(("manifest", "staging", "production", "promotion_approval", "content", "links"),
                          self.args()))
        bundle.update(draft=draft, publication_approval=approval)
        self.assertEqual(rehearse_release(bundle, lost_promotion=True, lost_publication=True)["publication"],
                         "published")
        frozen = freeze_release(dict(zip(("manifest", "staging", "production", "approval", "content", "links"),
                                         self.args())))
        changed = deepcopy(self.production)
        changed["drivehub"][0]["access_evidence"] = "changed"
        with self.assertRaises(ClientError):
            check_frozen_release(frozen, frozen["sha256"], self.staging, changed)
        for inventory in ({k: v for k, v in self.production.items() if k != "drivehub"},
                          dict(self.production, drivehub=[]),
                          dict(self.production, drivehub=self.production["drivehub"] * 2)):
            with self.assertRaises(ClientError):
                plan_promotion(self.manifest, self.staging, inventory, self.approval)

    def test_invalid_module_identity_and_syntax_block(self):
        for value in (7.0, True, 0, "7"):
            manifest = dict(self.manifest, drivehub=[dict(self.module, staging_id=value)])
            with self.subTest(value=value), self.assertRaises(ClientError):
                release_manifest(manifest)
        for shortcode in ('[drivehub id="99"]', '[drivehub id="7" extra="x"]',
                          '[[drivehub id="7"]]', '&#91;drivehub id="7"]'):
            content = self.content.replace('[drivehub id="7"]', shortcode)
            manifest = dict(self.manifest, content_sha256=sha256(content.encode()).hexdigest())
            staging = dict(self.staging, content_sha256=manifest["content_sha256"])
            approval = dict(self.approval, manifest_sha256=release_manifest(manifest)["manifest_sha256"])
            with self.subTest(shortcode=shortcode), self.assertRaises(ClientError):
                rewrite_release(manifest, staging, self.production, approval, content, self.links)

    def test_unused_or_duplicate_modules_block(self):
        with self.assertRaises(ClientError):
            release_manifest(dict(self.manifest, drivehub=[self.module, dict(self.module, source_id="other")]))
        content = self.content.replace('[drivehub id="7"]', "")
        manifest = dict(self.manifest, content_sha256=sha256(content.encode()).hexdigest())
        staging = dict(self.staging, content_sha256=manifest["content_sha256"])
        approval = dict(self.approval, manifest_sha256=release_manifest(manifest)["manifest_sha256"])
        with self.assertRaises(ClientError):
            rewrite_release(manifest, staging, self.production, approval, content, self.links)

import json
from pathlib import Path
import tempfile
import unittest

from camalanca.client import ClientError
from camalanca.promotion_apply import execute_promotion, journal_status, rehearse_promotion, reconcile_intent
from camalanca.references import publication_check
from camalanca.release import release_manifest
import test_references


class PromotionApplyTest(unittest.TestCase):
    def setUp(self):
        fixture = test_references.ReferenceTest()
        fixture.setUp()
        self.fixture = fixture
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "journal.json"
        self.current = fixture.production
        self.draft = None
        self.stage = fixture.staging
        self.calls = []

    def args(self):
        f = self.fixture
        return (f.manifest, f.staging, f.production, f.approval, f.content, f.links)

    def observe(self):
        return self.stage, self.current, self.draft

    def create(self, payload):
        self.calls.append(payload)
        f = self.fixture
        self.draft = {"target": f.production["target"], "source_id": "exhibit", "id": 30,
                      "status": "draft", "revision": "prod-r1",
                      "parent_id": payload["parent"],
                      "content_sha256": f.render()["content_sha256"]}
        self.current = dict(f.production, pages=f.production["pages"] + [
            {"source_id": "exhibit", "id": 30, "slug": "mostra", "status": "draft"}])

    def execute(self, create=None):
        return execute_promotion(*self.args(), journal=self.path, actor="operator",
                                 authorize=lambda plan, approval, actor: True,
                                 observe=self.observe, create_draft=create or self.create)

    def test_authorization_required_before_intent(self):
        for decision in (False, None, 1):
            with self.subTest(decision=decision), self.assertRaises(ClientError):
                execute_promotion(*self.args(), journal=self.path, actor="operator",
                                  observe=self.observe, create_draft=self.create,
                                  authorize=lambda plan, approval, actor: decision)
            self.assertFalse(self.path.exists())
            self.assertFalse(self.calls)

    def test_authorizer_receives_isolated_gate(self):
        def authorize(plan, approval, actor):
            self.assertEqual(actor, "operator")
            self.assertEqual(approval, self.fixture.approval)
            plan.clear()
            approval.clear()
            return True
        result = execute_promotion(*self.args(), journal=self.path, actor="operator",
                                   observe=self.observe, create_draft=self.create, authorize=authorize)
        self.assertEqual(result["state"], "recovered")

    def test_create_and_block_duplicate(self):
        result = self.execute()
        self.assertEqual(result["state"], "recovered")
        self.assertEqual(self.calls[0]["status"], "draft")
        self.assertEqual(self.calls[0]["parent"], 0)
        self.assertNotIn("stage.example.test", self.calls[0]["content"])
        self.assertEqual(json.loads(self.path.read_text())["records"][0]["draft_id"], 30)
        with self.assertRaises(ClientError):
            self.execute()
        self.assertEqual(len(self.calls), 1)

    def test_stale_before_write(self):
        self.stage = dict(self.stage, revision="changed")
        with self.assertRaises(ClientError):
            self.execute()
        self.assertFalse(self.calls)
        self.assertFalse(self.path.exists())

    def test_lost_response_requires_reconciliation(self):
        def lost(payload):
            self.create(payload)
            raise OSError()
        with self.assertRaises(ClientError):
            self.execute(lost)
        record = json.loads(self.path.read_text())["records"][0]
        self.assertEqual(record["state"], "ambiguous")
        with self.assertRaises(ClientError):
            self.execute()
        result = reconcile_intent(self.path, record["operation"], *self.args(), observe=self.observe)
        self.assertEqual(result["state"], "recovered")
        self.assertEqual(len(self.calls), 1)

    def test_no_write_can_be_reconciled_before_retry(self):
        def failed(payload):
            raise OSError()
        with self.assertRaises(ClientError):
            self.execute(failed)
        operation = json.loads(self.path.read_text())["records"][0]["operation"]
        result = reconcile_intent(self.path, operation, *self.args(), observe=self.observe)
        self.assertEqual(result["state"], "not_applied")
        self.assertEqual(self.execute()["state"], "recovered")

    def test_unrelated_change_blocks_write(self):
        self.current = dict(self.current, media=[])
        with self.assertRaises(ClientError):
            self.execute()
        self.assertFalse(self.calls)

    def test_target_mismatch_and_invalid_journal_block(self):
        self.path.write_text('{"version":1,"target":"wrong","records":[]}', encoding="utf-8")
        with self.assertRaises(ClientError):
            self.execute()
        self.assertFalse(self.calls)

    def test_featured_media_is_mapped_and_verified(self):
        f = self.fixture
        f.manifest = dict(f.manifest, featured_media="photo")
        f.approval = dict(f.approval, manifest_sha256=release_manifest(f.manifest)["manifest_sha256"])

        def create(payload):
            self.create(payload)
            self.draft["featured_media_id"] = payload["featured_media"]

        self.assertEqual(self.execute(create)["state"], "recovered")
        self.assertEqual(self.calls[0]["featured_media"], 20)
        approval = {k: v for k, v in self.draft.items() if k not in ("status", "featured_media_id", "parent_id")}
        approval.update(manifest_sha256=f.approval["manifest_sha256"], approver="reviewer")
        self.assertEqual(publication_check(*self.args(), self.draft, approval)["id"], 30)
        with self.assertRaises(ClientError):
            publication_check(*self.args(), dict(self.draft, featured_media_id=21), approval)

    def test_unknown_featured_media_rejected(self):
        self.fixture.manifest["featured_media"] = "missing"
        with self.assertRaises(ClientError):
            self.execute()
        self.assertFalse(self.calls)

    def test_wrong_parent_requires_reconciliation(self):
        def create(payload):
            self.create(payload)
            self.draft["parent_id"] = 99
        with self.assertRaises(ClientError):
            self.execute(create)
        operation = json.loads(self.path.read_text())["records"][0]["operation"]
        with self.assertRaises(ClientError):
            reconcile_intent(self.path, operation, *self.args(), observe=self.observe)

    def test_corrupt_journal_timestamp_blocks_reconciliation(self):
        def failed(payload):
            raise OSError()
        with self.assertRaises(ClientError):
            self.execute(failed)
        data = json.loads(self.path.read_text())
        record = data["records"][0]
        record["timestamp"] = "invalid"
        self.path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaises(ClientError):
            reconcile_intent(self.path, record["operation"], *self.args(), observe=self.observe)

    def test_simulation_and_redacted_status(self):
        manifest, staging, production, approval, content, links = self.args()
        bundle = dict(manifest=manifest, staging=staging, production=production,
                      approval=approval, content=content, links=links)
        for lost in (False, True):
            result = rehearse_promotion(bundle, lost_response=lost)
            self.assertEqual(result["state"], "recovered")
            self.assertEqual(result["live_writes"], 0)
            self.assertEqual(result["journal"]["requires_reconciliation"], 0)
        self.execute()
        status = journal_status(self.path, production["target"])
        self.assertEqual(status["counts"]["recovered"], 1)
        self.assertNotIn("exhibit", json.dumps(status))
        with self.assertRaises(ClientError):
            journal_status(self.path, "https://other.example.test")

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from camalanca.client import ClientError
from camalanca.draft import plan_draft
from camalanca.draft_journal import mark_ambiguous, record_intent, reconcile_intent
from camalanca.preview import preview_source


class DraftJournalTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "source.json"
        self.source.write_text(json.dumps({"source_id": "fixture", "slug": "fixture", "title": "Fixture",
                                           "type": "mostra", "summary": "Summary", "markdown": "Testo."}))
        self.snapshot = self.root / "snapshot.json"
        self.snapshot.write_text('{"pages":[]}')
        self.plan = plan_draft(self.source, self.snapshot)
        self.journal = self.root / "journal.json"
        self.target = "https://example.test/staging"

    def test_recover_and_reject_cross_target_or_duplicate_intent(self):
        op = record_intent(self.journal, self.target, self.plan, self.snapshot, "fixture")
        mark_ambiguous(self.journal, self.target, op, self.plan)
        with self.assertRaises(ClientError):
            record_intent(self.journal, self.target, self.plan, self.snapshot, "fixture")
        with self.assertRaises(ClientError):
            reconcile_intent(self.journal, "https://example.test/production", op, self.plan, self.snapshot)
        rendered = preview_source(self.source)
        page = {"id": 12, "status": "draft", **{k: rendered[k] for k in
                ("source_id", "slug", "title", "content_sha256")}}
        self.snapshot.write_text(json.dumps({"pages": [page]}))
        self.assertEqual(reconcile_intent(self.journal, self.target, op, self.plan, self.snapshot), "recovered")
        self.assertEqual(json.loads(self.journal.read_text())["mappings"], {"fixture": 12})
        with self.assertRaises(ClientError):
            reconcile_intent(self.journal, self.target, op, self.plan, self.snapshot)

    def test_persistence_failure_prevents_intent(self):
        with patch("camalanca.draft_journal._persist", side_effect=ClientError("failed")):
            with self.assertRaises(ClientError):
                record_intent(self.journal, self.target, self.plan, self.snapshot, "fixture")
        self.assertFalse(self.journal.exists())
        self.assertFalse(self.journal.with_suffix(".json.lock").exists())

    def test_intent_rejects_id_owned_by_another_source(self):
        rendered = preview_source(self.source)
        page = {"id": 12, "status": "draft", **{k: rendered[k] for k in
                ("source_id", "slug", "title", "content_sha256")}}
        page["slug"] = "previous"
        self.snapshot.write_text(json.dumps({"pages": [page]}))
        plan = plan_draft(self.source, self.snapshot)
        self.journal.write_text(json.dumps({"version": 1, "target": self.target,
                                            "mappings": {"other": 12}, "audit": []}))
        before = self.journal.read_bytes()
        with self.assertRaisesRegex(ClientError, "già associato"):
            record_intent(self.journal, self.target, plan, self.snapshot, "fixture")
        self.assertEqual(self.journal.read_bytes(), before)

    def test_rejects_inconsistent_audit_without_modifying_journal(self):
        op = record_intent(self.journal, self.target, self.plan, self.snapshot, "fixture")
        original = json.loads(self.journal.read_text())
        for state in ("recovered", "pending"):
            with self.subTest(state=state):
                data = json.loads(json.dumps(original))
                if state == "recovered":
                    data["audit"][0]["state"] = state
                else:
                    data["audit"].append({**data["audit"][0], "operation": "0" * 32})
                self.journal.write_text(json.dumps(data))
                before = self.journal.read_bytes()
                with self.assertRaisesRegex(ClientError, "Journal bozze non valido"):
                    mark_ambiguous(self.journal, self.target, op, self.plan)
                self.assertEqual(self.journal.read_bytes(), before)

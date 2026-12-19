import contextlib
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from camalanca.cli import main
from camalanca.client import ClientError
from camalanca.media_plan import plan_media, reconcile_media


class MediaPlanTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "test.pdf").write_bytes(b"%PDF-1.7\nSynthetic\n")
        self.manifest = self.root / "manifest.json"
        self.snapshot = self.root / "snapshot.json"
        self.media = {"source_id": "doc-1", "file": "test.pdf", "alt": "", "caption": "Caption", "rights": "reviewed", "source": "fixture"}
        self.manifest.write_text(json.dumps({"media": [self.media]}), encoding="utf-8")
        self.write_snapshot([])

    def write_snapshot(self, media):
        normalized = [{"url": "https://example.test/media.pdf", **item} for item in media]
        self.snapshot.write_text(json.dumps({"media": normalized}), encoding="utf-8")

    def test_create_reuse_and_conflict(self):
        plan = plan_media(self.manifest, self.snapshot)
        item = plan["items"][0]
        self.assertEqual(item["action"], "create")
        self.assertIsNone(item["attachment_id"])
        record = {k: v for k, v in item["media"].items() if k != "bytes"}
        record["url"] = "https://example.test/media.pdf"
        record["id"] = 9
        self.write_snapshot([record])
        reused = plan_media(self.manifest, self.snapshot)["items"][0]
        self.assertEqual((reused["action"], reused["attachment_id"]), ("reuse", 9))
        self.write_snapshot([{**record, "sha256": "0" * 64}])
        with self.assertRaisesRegex(ClientError, "differenti"):
            plan_media(self.manifest, self.snapshot)

    def test_cli_requires_explicit_dry_run_and_redacts_error(self):
        output, error = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            status = main(["media", "plan", str(self.manifest), "--snapshot", str(self.snapshot), "--dry-run"])
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(output.getvalue())["data"]["items"][0]["action"], "create")
        self.snapshot.write_text("{}", encoding="utf-8")
        output, error = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            status = main(["media", "plan", str(self.manifest), "--snapshot", str(self.snapshot), "--dry-run"])
        self.assertEqual(status, 1)
        self.assertEqual(output.getvalue(), "")
        self.assertNotIn(str(self.root), error.getvalue())

    def test_metadata_change_is_a_conflict(self):
        item = plan_media(self.manifest, self.snapshot)["items"][0]
        record = {k: v for k, v in item["media"].items() if k != "bytes"}
        record["url"] = "https://example.test/media.pdf"
        record.update(id=9, caption="Different")
        self.write_snapshot([record])
        with self.assertRaisesRegex(ClientError, "differenti"):
            plan_media(self.manifest, self.snapshot)

    def test_rejects_duplicate_mapping_and_modified_manifest(self):
        plan = plan_media(self.manifest, self.snapshot)
        record = {k: v for k, v in plan["items"][0]["media"].items() if k != "bytes"}
        record["url"] = "https://example.test/media.pdf"
        self.write_snapshot([{**record, "id": 9}, {**record, "id": 10}])
        with self.assertRaisesRegex(ClientError, "ambigua"):
            plan_media(self.manifest, self.snapshot)
        self.write_snapshot([])
        from camalanca.media_plan import check_media as original
        def mutate(path):
            value = original(path)
            path.write_text('{}', encoding='utf-8')
            return value
        with patch("camalanca.media_plan.check_media", side_effect=mutate):
            with self.assertRaisesRegex(ClientError, "modificato"):
                plan_media(self.manifest, self.snapshot)

    def test_reconciliation_recovers_completed_create_or_reports_missing(self):
        plan = plan_media(self.manifest, self.snapshot)
        self.write_snapshot([])
        result = reconcile_media(plan, self.snapshot)
        self.assertEqual((result["state"], result["items"][0]["state"]), ("incomplete", "missing"))
        record = {key: value for key, value in plan["items"][0]["media"].items() if key != "bytes"}
        record.update(id=27, url="https://example.test/media.pdf")
        self.write_snapshot([record])
        result = reconcile_media(plan, self.snapshot)
        self.assertEqual((result["state"], result["items"][0]["state"], result["items"][0]["attachment_id"]),
                         ("complete", "recovered", 27))
        self.assertEqual(len(result["reconciliation_sha256"]), 64)

    def test_reconciliation_rejects_drift_and_cli_emits_recovery_record(self):
        plan = plan_media(self.manifest, self.snapshot)
        record = {key: value for key, value in plan["items"][0]["media"].items() if key != "bytes"}
        record.update(id=27, url="https://example.test/media.pdf", caption="Drift")
        self.write_snapshot([record])
        with self.assertRaisesRegex(ClientError, "conflitto"):
            reconcile_media(plan, self.snapshot)

        record["caption"] = self.media["caption"]
        self.write_snapshot([record])
        plan_path = self.root / "plan.json"
        plan_path.write_text(json.dumps({"mode": "offline", "data": plan}), encoding="utf-8")
        output, error = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            status = main(["media", "reconcile", "--plan", str(plan_path), "--snapshot", str(self.snapshot)])
        self.assertEqual((status, error.getvalue()), (0, ""))
        data = json.loads(output.getvalue())["data"]
        self.assertEqual((data["state"], data["items"][0]["state"], data["items"][0]["attachment_id"]),
                         ("complete", "recovered", 27))

    def test_reconciliation_rejects_reused_url_drift(self):
        record = {
            "id": 9, "source_id": self.media["source_id"],
            "sha256": sha256((self.root / self.media["file"]).read_bytes()).hexdigest(),
            "mime": "application/pdf", "alt": self.media["alt"],
            "caption": self.media["caption"], "rights": self.media["rights"],
            "source": self.media["source"], "url": "https://example.test/first.pdf",
        }
        self.write_snapshot([record])
        plan = plan_media(self.manifest, self.snapshot)
        self.write_snapshot([{**record, "url": "https://example.test/second.pdf"}])
        with self.assertRaisesRegex(ClientError, "URL"):
            reconcile_media(plan, self.snapshot)

    def test_synthetic_cli_flow_check_plan_preview_draft_and_reconcile(self):
        pdf = b"%PDF-1.7\nSynthetic flow\n"
        (self.root / "test.pdf").write_bytes(pdf)
        media_record = {
            "id": 9, "source_id": "doc-1", "sha256": sha256(pdf).hexdigest(),
            "mime": "application/pdf", "alt": "", "caption": "Caption",
            "rights": "reviewed", "source": "fixture", "url": "https://example.test/media.pdf",
        }
        self.write_snapshot([media_record])
        source = self.root / "source.json"
        source.write_text(json.dumps({
            "source_id": "page.1", "slug": "sample-page", "title": "Sample page",
            "type": "mostra", "summary": "Synthetic summary", "markdown": "Testo.",
            "media": ["doc-1"],
        }), encoding="utf-8")
        pages = self.root / "pages.json"
        pages.write_text(json.dumps({"pages": []}), encoding="utf-8")

        def invoke(*args):
            output, error = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
                status = main(list(args))
            self.assertEqual((status, error.getvalue()), (0, ""))
            return json.loads(output.getvalue())["data"]

        checked = invoke("media", "check", str(self.manifest))
        self.assertEqual(checked[0]["source_id"], "doc-1")
        plan = invoke("media", "plan", str(self.manifest), "--snapshot", str(self.snapshot), "--dry-run")
        plan_path = self.root / "media-plan.json"
        plan_path.write_text(json.dumps({"mode": "offline", "data": plan}), encoding="utf-8")
        preview = invoke("preview", str(source), "--media-plan", str(plan_path))
        draft = invoke("draft", str(source), "--snapshot", str(pages), "--dry-run", "--media-plan", str(plan_path))
        self.assertIn('<a href="https://example.test/media.pdf">Apri il documento PDF</a>', draft["proposal"]["content"])
        self.assertNotIn("<!-- wp:image ", draft["proposal"]["content"])
        self.assertEqual(draft["proposal"]["content"], preview["content"])
        reconciled = invoke("media", "reconcile", "--plan", str(plan_path), "--snapshot", str(self.snapshot))
        self.assertEqual((reconciled["state"], reconciled["items"][0]["state"]), ("complete", "reused"))


    def test_cli_media_plan_rejects_duplicate_keys_and_oversize(self):
        from camalanca.cli import _read_media_plan
        from camalanca.client import ClientError
        path = self.root / "plan.json"
        for raw in (b'{"mode":"online","mode":"offline","data":{}}', b" " * 1_000_001):
            path.write_bytes(raw)
            with self.assertRaisesRegex(ClientError, "Piano media"):
                _read_media_plan(path)


if __name__ == "__main__":
    unittest.main()

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from camalanca.cli import main
from camalanca.client import ClientError
from camalanca.media_plan import plan_media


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
        self.snapshot.write_text(json.dumps({"media": media}), encoding="utf-8")

    def test_create_reuse_and_conflict(self):
        plan = plan_media(self.manifest, self.snapshot)
        item = plan["items"][0]
        self.assertEqual(item["action"], "create")
        self.assertIsNone(item["attachment_id"])
        record = {k: v for k, v in item["media"].items() if k != "bytes"}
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
        record.update(id=9, caption="Different")
        self.write_snapshot([record])
        with self.assertRaisesRegex(ClientError, "differenti"):
            plan_media(self.manifest, self.snapshot)

    def test_rejects_duplicate_mapping_and_modified_manifest(self):
        plan = plan_media(self.manifest, self.snapshot)
        record = {k: v for k, v in plan["items"][0]["media"].items() if k != "bytes"}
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


if __name__ == "__main__":
    unittest.main()

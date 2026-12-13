import contextlib
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
import unittest

from camalanca.cli import main
from camalanca.client import ClientError
from camalanca.draft import plan_draft
from camalanca.preview import preview_source


class DraftPlanTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.source = root / "source.json"
        self.snapshot = root / "snapshot.json"
        self.source.write_text(json.dumps({
            "source_id": "sample.01", "slug": "mostra-locale", "title": "Mostra locale",
            "type": "mostra", "summary": "Sommario di prova", "markdown": "## Sezione\nTesto.",
        }), encoding="utf-8")
        rendered = preview_source(self.source)
        self.page = {
            "id": 12, "status": "draft",
            **{key: rendered[key] for key in ("source_id", "title", "slug", "content_sha256")},
        }

    def write_snapshot(self, *pages):
        self.snapshot.write_text(json.dumps({"pages": pages}), encoding="utf-8")

    def test_cli_builds_create_plan_without_changing_inputs(self):
        self.write_snapshot()
        original = self.source.read_bytes(), self.snapshot.read_bytes()
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            status = main(["draft", str(self.source), "--snapshot", str(self.snapshot), "--dry-run"])
        self.assertEqual((status, stderr.getvalue()), (0, ""))
        plan = json.loads(stdout.getvalue())["data"]
        self.assertEqual((plan["action"], plan["page_id"]), ("create", None))
        self.assertEqual(plan["proposal"]["status"], "draft")
        self.assertEqual(plan["proposal"]["content_sha256"], self.page["content_sha256"])
        serialized = json.dumps(plan["proposal"], sort_keys=True, ensure_ascii=True,
                                separators=(",", ":")).encode("ascii")
        self.assertEqual(plan["proposal_sha256"], sha256(serialized).hexdigest())
        self.assertEqual((self.source.read_bytes(), self.snapshot.read_bytes()), original)

    def test_uses_stable_identity_for_update_and_unchanged(self):
        self.write_snapshot(self.page)
        current = plan_draft(self.source, self.snapshot)
        self.assertEqual((current["action"], current["page_id"]), ("unchanged", 12))
        self.write_snapshot({**self.page, "slug": "slug-precedente"})
        update = plan_draft(self.source, self.snapshot)
        self.assertEqual((update["action"], update["page_id"]), ("update", 12))
        self.assertNotEqual(update["snapshot_sha256"], current["snapshot_sha256"])
        self.assertEqual(update["proposal_sha256"], current["proposal_sha256"])

    def test_conflicts_stop_planning(self):
        for page, message in (
            ({**self.page, "status": "publish"}, "non è una bozza"),
            ({**self.page, "source_id": None}, "Slug già presente"),
            ({**self.page, "source_id": "different", "slug": "MOSTRA-LOCALE"}, "Slug già presente"),
        ):
            with self.subTest(page=page):
                self.write_snapshot(page)
                with self.assertRaisesRegex(ClientError, message):
                    plan_draft(self.source, self.snapshot)

    def test_ambiguous_snapshot_is_rejected(self):
        for pages in (
            [self.page, {**self.page, "id": 13}],
            [self.page, {**self.page, "source_id": None}],
            [{**self.page, "content_sha256": "unknown"}],
        ):
            with self.subTest(pages=pages):
                self.write_snapshot(*pages)
                with self.assertRaisesRegex(ClientError, "Istantanea"):
                    plan_draft(self.source, self.snapshot)

    def test_media_reuse_is_included_in_draft_content_and_fingerprint(self):
        source = json.loads(self.source.read_text(encoding="utf-8"))
        source["media"] = ["photo.01"]
        self.source.write_text(json.dumps(source), encoding="utf-8")
        self.write_snapshot()
        media_plan = {"items": [{
            "action": "reuse", "attachment_id": 31,
            "media": {"source_id": "photo.01", "url": "https://example.test/photo.jpg", "alt": "La sala"},
        }]}
        plan = plan_draft(self.source, self.snapshot, media_plan=media_plan)
        self.assertIn('<!-- wp:image {"id":31} -->', plan["proposal"]["content"])
        self.assertEqual(plan["proposal"]["content_sha256"],
                         sha256(plan["proposal"]["content"].encode("utf-8")).hexdigest())


if __name__ == "__main__":
    unittest.main()

import contextlib
from copy import deepcopy
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
import unittest

from camalanca.cli import main
from camalanca.client import ClientError
from camalanca.draft import diff_draft, plan_draft, plan_draft_batch, reconcile_draft_batch
from camalanca.draft import _digest
from camalanca.draft_inventory import draft_inventory


class DraftInventoryTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.target = "https://stage.example.test"
        self.records = [
            {"id": 12, "slug": "mostra", "status": "draft", "title": {"raw": "Mostra"},
             "content": {"raw": "<p>È una prova</p>"}},
            {"id": 13, "slug": "altra", "status": "publish", "title": {"raw": "Altra"},
             "content": {"raw": ""}},
        ]
        self.export = {"target": self.target, "per_page": 1, "pages": [
            {"page": i + 1, "total": 2, "total_pages": 2, "records": [record]}
            for i, record in enumerate(self.records)]}
        self.identities = {"target": self.target, "sources": [{"id": 12, "source_id": "exhibit"}]}

    def test_inventory_preserves_raw_hash_and_unmapped_pages(self):
        result = draft_inventory(self.export, self.identities, target=self.target)["pages"]
        self.assertEqual(result[0]["content_sha256"], sha256("<p>È una prova</p>".encode()).hexdigest())
        self.assertEqual(result[0]["source_id"], "exhibit")
        self.assertIsNone(result[1]["source_id"])

    def test_rejects_incomplete_ambiguous_or_wrong_target(self):
        for mutate in (lambda x: x["pages"].pop(),
                       lambda x: x["pages"][1]["records"][0].update(id=12),
                       lambda x: x["pages"][0]["records"][0].update(content={"rendered": "x"}),
                       lambda x: x.update(target="https://other.example.test")):
            export = deepcopy(self.export)
            mutate(export)
            with self.assertRaises(ClientError):
                draft_inventory(export, self.identities, target=self.target)
        for sources in ([{"id": 99, "source_id": "missing"}],
                        self.identities["sources"] * 2):
            with self.assertRaises(ClientError):
                draft_inventory(self.export, dict(self.identities, sources=sources), target=self.target)

    def test_cli_snapshot_batch_and_diff(self):
        def write(name, value):
            path = self.root / name
            path.write_text(json.dumps(value), encoding="utf-8")
            return path
        export = write("export.json", self.export)
        identities = write("ids.json", self.identities)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main(["draft-inventory", "--export", str(export), "--identities", str(identities),
                         "--target", self.target])
        self.assertEqual(code, 0)
        snapshot = write("snapshot.json", json.loads(output.getvalue()))
        source = {"source_id": "exhibit", "slug": "mostra", "title": "Mostra",
                  "type": "mostra", "summary": "Sommario", "markdown": "Testo."}
        first = write("first.json", source)
        second = write("second.json", dict(source, source_id="other", slug="seconda"))
        plan = plan_draft(first, snapshot)
        self.assertEqual(diff_draft(plan, snapshot)["changed_fields"], ["content_sha256"])
        batch = plan_draft_batch([second, first], snapshot)
        self.assertEqual(batch, plan_draft_batch([first, second], snapshot))
        with self.assertRaises(ClientError):
            plan_draft_batch([first, first], snapshot)
        plan_file = write("plan.json", {"mode": "offline", "data": plan})
        for args in (["draft-diff", "--plan", str(plan_file), "--snapshot", str(snapshot)],
                     ["draft-batch", "--source", str(first), "--source", str(second),
                      "--snapshot", str(snapshot), "--dry-run"]):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(args), 0)

    def test_batch_media_and_partial_recovery(self):
        baseline = self.root / "baseline.json"
        baseline.write_text('{"pages":[]}', encoding="utf-8")
        source = {"source_id": "first", "slug": "first", "title": "First", "type": "mostra",
                  "summary": "Summary", "markdown": "Testo.", "media": ["photo"]}
        first, second = self.root / "first.json", self.root / "second.json"
        first.write_text(json.dumps(source), encoding="utf-8")
        second.write_text(json.dumps(dict(source, source_id="second", slug="second")), encoding="utf-8")
        media = {"items": [{"action": "reuse", "attachment_id": 7,
                            "media": {"source_id": "photo", "url": "https://example.test/photo.jpg", "alt": "Sala", "mime": "image/jpeg"}}]}
        batch = plan_draft_batch([first, second], baseline, media_plan=media)
        self.assertTrue(all('<!-- wp:image {"id":7} -->' in p["proposal"]["content"] for p in batch["plans"]))
        current = self.root / "current.json"
        proposal = batch["plans"][0]["proposal"]
        page = {k: proposal[k] for k in ("source_id", "slug", "title", "content_sha256", "status")}
        page["id"] = 12
        current.write_text(json.dumps({"pages": [page]}), encoding="utf-8")
        result = reconcile_draft_batch(batch, baseline, current)
        self.assertEqual([x["state"] for x in result["items"]], ["recovered", "not_applied"])
        current.write_text(json.dumps({"pages": [dict(page, title="Unexpected")]}), encoding="utf-8")
        with self.assertRaises(ClientError):
            reconcile_draft_batch(batch, baseline, current)

    def test_batch_rejects_unrelated_drift_and_tampering(self):
        baseline = self.root / "baseline.json"
        baseline.write_text('{"pages":[]}', encoding="utf-8")
        source = self.root / "source.json"
        source.write_text(json.dumps({"source_id": "first", "slug": "first", "title": "First",
                                      "type": "mostra", "summary": "Summary", "markdown": "Testo."}))
        batch = plan_draft_batch([source], baseline)
        current = self.root / "current.json"
        current.write_text(json.dumps({"pages": [{"id": 99, "source_id": None, "slug": "other",
                                                 "title": "Other", "status": "publish",
                                                 "content_sha256": "a" * 64}]}))
        with self.assertRaises(ClientError):
            reconcile_draft_batch(batch, baseline, current)
        with self.assertRaises(ClientError):
            reconcile_draft_batch(dict(batch, batch_sha256="0" * 64), baseline, baseline)

    def test_batch_cli_with_media_and_reconciliation(self):
        def write(name, data):
            path = self.root / name
            path.write_text(json.dumps(data), encoding="utf-8")
            return path
        baseline = write("baseline.json", {"pages": []})
        source = write("source.json", {"source_id": "first", "slug": "first", "title": "First",
                                       "type": "mostra", "summary": "Summary", "markdown": "Testo.",
                                       "media": ["photo"]})
        items = [{"action": "reuse", "attachment_id": 7,
                  "media": {"source_id": "photo", "url": "https://example.test/photo.jpg", "alt": "Sala", "mime": "image/jpeg"}}]
        media = write("media.json", {"mode": "offline", "data": {"items": items, "plan_sha256": _digest(items)}})
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(main(["draft-batch", "--source", str(source), "--snapshot", str(baseline),
                                   "--media-plan", str(media), "--dry-run"]), 0)
        batch = write("batch.json", json.loads(output.getvalue()))
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(main(["draft-batch-reconcile", "--plan", str(batch), "--baseline", str(baseline),
                                   "--snapshot", str(baseline)]), 0)
        self.assertEqual(json.loads(output.getvalue())["data"]["items"][0]["state"], "not_applied")

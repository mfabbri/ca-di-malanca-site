import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from camalanca.cli import main
from camalanca.client import ClientError
from camalanca.media_inventory import inventory_snapshot
from camalanca.media_metadata import media_description


class MediaInventoryTest(unittest.TestCase):
    def setUp(self):
        self.origin = "https://staging.example.test"
        self.media = dict(source_id="sample", sha256="a" * 64, mime="application/pdf",
                          alt="", caption="Sample", rights="fixture", source="fixture")
        self.record = dict(id=42, source_url=self.origin + "/uploads/sample.pdf",
                           mime_type=self.media["mime"], alt_text="",
                           caption={"raw": "Sample"}, description={"raw": media_description(self.media)})
        self.export = dict(origin=self.origin, per_page=1, pages=[
            dict(page=1, total=2, total_pages=2, records=[{"id": 3, "description": {"raw": "other"}}]),
            dict(page=2, total=2, total_pages=2, records=[self.record]),
        ])

    def test_complete_inventory_and_cli(self):
        snapshot = inventory_snapshot(self.export, [self.media], origin=self.origin)
        self.assertEqual(snapshot["media"][0]["id"], 42)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            export, expected = root / "export.json", root / "expected.json"
            export.write_text(json.dumps(self.export), encoding="utf-8")
            expected.write_text(json.dumps([self.media]), encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = main(["media", "inventory", "--export", str(export),
                               "--expected", str(expected), "--origin", self.origin])
            self.assertEqual(result, 0)
            self.assertEqual(json.loads(output.getvalue()), snapshot)

    def test_reject_incomplete_inconsistent_and_duplicate_pages(self):
        import copy
        mutations = [
            lambda x: x["pages"].pop(),
            lambda x: x["pages"].reverse(),
            lambda x: x["pages"][1].update(total=3),
            lambda x: x["pages"][1]["records"][0].update(id=3),
            lambda x: x["pages"][1].update(records=[]),
            lambda x: x.update(per_page=True),
            lambda x: x.update(origin="https://other.example.test"),
            lambda x: x["pages"][1]["records"][0].update(alt_text="drift"),
            lambda x: x["pages"][1]["records"][0].update(source_url="https://other.example.test/file"),
        ]
        for mutate in mutations:
            with self.subTest(mutation=mutate):
                export = copy.deepcopy(self.export)
                mutate(export)
                with self.assertRaises(ClientError):
                    inventory_snapshot(export, [self.media], origin=self.origin)

    def test_empty_inventory_and_duplicate_expected(self):
        empty = dict(origin=self.origin, per_page=10, pages=[
            dict(page=1, total=0, total_pages=0, records=[])])
        self.assertEqual(inventory_snapshot(empty, [], origin=self.origin), {"media": []})
        with self.assertRaises(ClientError):
            inventory_snapshot(self.export, [self.media, self.media], origin=self.origin)


if __name__ == "__main__":
    unittest.main()

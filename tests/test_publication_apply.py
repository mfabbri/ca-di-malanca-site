import contextlib
from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile
import unittest

from camalanca.cli import main
from camalanca.client import ClientError
from camalanca.publication_apply import (execute_publication, reconcile_publication,
                                        reconcile_publication_intent, rehearse_publication)
import test_references


class PublicationApplyTest(unittest.TestCase):
    def setUp(self):
        f = test_references.ReferenceTest()
        f.setUp()
        self.f = f
        self.draft = {"target": f.production["target"], "source_id": "exhibit", "id": 30,
                      "status": "draft", "revision": "prod-r1",
                      "content_sha256": f.render()["content_sha256"], "parent_id": 0}
        self.approval = {k: v for k, v in self.draft.items() if k not in ("status", "parent_id")}
        self.approval.update(manifest_sha256=f.approval["manifest_sha256"], approver="reviewer")
        self.page = deepcopy(self.draft)
        self.inventory = deepcopy(f.production)
        self.inventory["pages"].append({"source_id": "exhibit", "id": 30, "slug": "mostra", "status": "draft"})
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "journal.json"
        self.calls = 0

    def args(self):
        f = self.f
        return (f.manifest, f.staging, f.production, f.approval, f.content, f.links, self.draft, self.approval)

    def observe(self):
        return deepcopy((self.f.staging, self.inventory, self.page))

    def publish(self, gate):
        self.calls += 1
        self.page["status"] = self.inventory["pages"][-1]["status"] = "publish"

    def execute(self, authorize=lambda gate, approval: True, publish=None):
        return execute_publication(*self.args(), journal=self.path, observe=self.observe,
                                   authorize=authorize, publish=publish or self.publish)

    def test_publishes_only_once(self):
        self.assertEqual(self.execute()["state"], "published")
        with self.assertRaises(ClientError):
            self.execute()
        self.assertEqual(self.calls, 1)

    def test_denied_and_stale_block_before_write(self):
        with self.assertRaises(ClientError):
            self.execute(authorize=lambda gate, approval: False)
        self.page["revision"] = "changed"
        with self.assertRaises(ClientError):
            self.execute()
        self.assertFalse(self.path.exists())
        self.assertEqual(self.calls, 0)

    def test_lost_response_reconciles_without_second_write(self):
        def lost(gate):
            self.publish(gate)
            raise OSError()
        with self.assertRaises(ClientError):
            self.execute(publish=lost)
        record = json.loads(self.path.read_text())["records"][0]
        self.assertEqual(record["state"], "ambiguous")
        with self.assertRaises(ClientError):
            self.execute()
        result = reconcile_publication_intent(*self.args(), journal=self.path,
                                              operation=record["operation"], observe=self.observe)
        self.assertEqual(result["state"], "published")
        self.assertEqual(self.calls, 1)

    def test_unrelated_changes_and_revision_drift_block_recovery(self):
        self.page["status"] = self.inventory["pages"][-1]["status"] = "publish"
        self.page["revision"] = "different"
        with self.assertRaises(ClientError):
            reconcile_publication(*self.args(), self.inventory, self.page)
        self.page["revision"] = self.draft["revision"]
        self.inventory["media"] = []
        with self.assertRaises(ClientError):
            reconcile_publication(*self.args(), self.inventory, self.page)

    def test_failed_attempt_can_be_reconciled_before_retry(self):
        def failed(gate):
            raise OSError()
        with self.assertRaises(ClientError):
            self.execute(publish=failed)
        record = json.loads(self.path.read_text())["records"][0]
        result = reconcile_publication_intent(*self.args(), journal=self.path,
                                              operation=record["operation"], observe=self.observe)
        self.assertEqual(result["state"], "not_applied")
        self.execute()
        self.assertEqual(len(json.loads(self.path.read_text())["records"]), 2)

    def test_simulation_cli(self):
        bundle = dict(zip(("manifest", "staging", "production", "promotion_approval", "content", "links",
                           "draft", "publication_approval"), self.args()))
        for lost in (False, True):
            self.assertEqual(rehearse_publication(bundle, lost_response=lost)["live_writes"], 0)
        path = Path(self.temp.name) / "bundle.json"
        path.write_text(json.dumps(bundle), encoding="utf-8")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(main(["publication-rehearse", str(path), "--lost-response"]), 0)
        self.assertEqual(json.loads(output.getvalue())["data"]["state"], "published")


if __name__ == "__main__":
    unittest.main()

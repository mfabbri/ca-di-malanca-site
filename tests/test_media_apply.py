import json
from pathlib import Path
import tempfile
import unittest

from camalanca.client import ClientError
from camalanca.media_apply import apply_media_plan
from camalanca.media_plan import plan_media


class MediaApplyTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.ledger = self.root / "private" / "media-ledger.json"
        self.ledger.parent.mkdir()
        self.payload = b"%PDF-1.7\nSynthetic upload fixture\n"
        (self.root / "sample.pdf").write_bytes(self.payload)
        self.manifest = self.root / "manifest.json"
        self.manifest.write_text(json.dumps({"media": [{
            "source_id": "doc.synthetic.1", "file": "sample.pdf", "alt": "",
            "caption": "Synthetic caption", "rights": "reviewed fixture",
            "source": "synthetic test source",
        }]}), encoding="utf-8")
        self.snapshot = self.root / "snapshot.json"
        self.write_snapshot([])

    def write_snapshot(self, media):
        self.snapshot.write_text(json.dumps({"media": media}), encoding="utf-8")

    def test_create_persists_mapping_and_audit_and_replay_never_uploads_twice(self):
        plan = plan_media(self.manifest, self.snapshot)
        calls = []

        def upload(content, metadata):
            calls.append((content, metadata))
            return {"id": 71, "url": "https://media.example.test/doc.pdf"}

        applied = apply_media_plan(plan, self.manifest, self.snapshot, self.ledger, uploader=upload)
        self.assertEqual((applied["state"], applied["items"][0]["state"], len(calls)),
                         ("complete", "created", 1))
        self.assertEqual(calls[0][0], self.payload)
        self.assertEqual(calls[0][1]["caption"], "Synthetic caption")
        ledger = json.loads(self.ledger.read_text(encoding="utf-8"))
        self.assertEqual((ledger["mappings"][0]["id"], ledger["audit"][0]["state"]), (71, "complete"))

        replay = apply_media_plan(plan, self.manifest, self.snapshot, self.ledger,
                                  uploader=lambda *_: self.fail("Replay attempted a second upload"))
        self.assertEqual(replay["items"][0]["state"], "mapped")
        self.assertEqual(len(json.loads(self.ledger.read_text(encoding="utf-8"))["mappings"]), 1)

    def test_ambiguous_upload_is_durable_and_blocks_automatic_retry(self):
        plan = plan_media(self.manifest, self.snapshot)
        calls = []

        def interrupted(*_):
            calls.append(True)
            raise TimeoutError("synthetic ambiguous result")

        with self.assertRaisesRegex(ClientError, "ambiguo"):
            apply_media_plan(plan, self.manifest, self.snapshot, self.ledger, uploader=interrupted)
        self.assertEqual(json.loads(self.ledger.read_text(encoding="utf-8"))["audit"][0]["state"], "ambiguous")
        with self.assertRaisesRegex(ClientError, "riconciliare"):
            apply_media_plan(plan, self.manifest, self.snapshot, self.ledger, uploader=interrupted)
        self.assertEqual(len(calls), 1)

        media = plan["items"][0]["media"]
        self.write_snapshot([{
            "id": 72, "source_id": media["source_id"], "sha256": media["sha256"],
            "mime": media["mime"], "alt": media["alt"], "caption": media["caption"],
            "rights": media["rights"], "source": media["source"],
            "url": "https://media.example.test/recovered.pdf",
        }])
        reconciled_plan = plan_media(self.manifest, self.snapshot)
        recovered = apply_media_plan(reconciled_plan, self.manifest, self.snapshot, self.ledger,
                                     uploader=interrupted)
        ledger = json.loads(self.ledger.read_text(encoding="utf-8"))
        self.assertEqual((recovered["items"][0]["state"], ledger["mappings"][0]["id"],
                          ledger["audit"][0]["state"], len(calls)),
                         ("recovered", 72, "recovered", 1))

    def test_reuse_persists_mapping_without_upload(self):
        plan = plan_media(self.manifest, self.snapshot)
        item = plan["items"][0]["media"]
        self.write_snapshot([{
            "id": 19, "source_id": item["source_id"], "sha256": item["sha256"],
            "mime": item["mime"], "alt": item["alt"], "caption": item["caption"],
            "rights": item["rights"], "source": item["source"],
            "url": "https://media.example.test/existing.pdf",
        }])
        plan = plan_media(self.manifest, self.snapshot)
        result = apply_media_plan(plan, self.manifest, self.snapshot, self.ledger,
                                  uploader=lambda *_: self.fail("Reuse attempted an upload"))
        ledger = json.loads(self.ledger.read_text(encoding="utf-8"))
        self.assertEqual((plan["items"][0]["action"], result["items"][0]["state"],
                          ledger["mappings"][0]["id"], ledger["audit"][0]["state"]),
                         ("reuse", "reused", 19, "reused"))

    def test_file_drift_and_existing_lock_fail_before_upload(self):
        plan = plan_media(self.manifest, self.snapshot)
        (self.root / "sample.pdf").write_bytes(b"%PDF-1.7\nChanged after planning\n")
        with self.assertRaisesRegex(ClientError, "coerente con lo snapshot"):
            apply_media_plan(plan, self.manifest, self.snapshot, self.ledger,
                             uploader=lambda *_: self.fail("Changed file reached uploader"))
        self.assertFalse(self.ledger.exists())

        (self.root / "sample.pdf").write_bytes(self.payload)
        self.ledger.with_name(self.ledger.name + ".lock").write_text("busy", encoding="utf-8")
        with self.assertRaisesRegex(ClientError, "lock"):
            apply_media_plan(plan, self.manifest, self.snapshot, self.ledger,
                             uploader=lambda *_: self.fail("Locked ledger reached uploader"))

    def test_rejects_stale_plan_unsafe_response_and_repository_ledger_path(self):
        plan = plan_media(self.manifest, self.snapshot)
        tampered = {**plan, "snapshot_sha256": "0" * 64}
        uploader = lambda *_: self.fail("Invalid plan reached uploader")
        with self.assertRaisesRegex(ClientError, "non valido"):
            apply_media_plan(tampered, self.manifest, self.snapshot, self.ledger, uploader=uploader)

        with self.assertRaisesRegex(ClientError, "ambiguo"):
            apply_media_plan(plan, self.manifest, self.snapshot, self.ledger,
                             uploader=lambda *_: {"id": 71, "url": "http://unsafe.example.test/doc.pdf"})
        with self.assertRaisesRegex(ClientError, "non persistibili"):
            apply_media_plan(plan, self.manifest, self.snapshot, Path(__file__).resolve(), uploader=uploader)


if __name__ == "__main__":
    unittest.main()

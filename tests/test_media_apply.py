import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from camalanca.client import ClientError, Target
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

    def test_reuse_rejects_url_drift_against_persisted_mapping(self):
        plan = plan_media(self.manifest, self.snapshot)
        apply_media_plan(plan, self.manifest, self.snapshot, self.ledger,
                         uploader=lambda *_: {"id": 71, "url": "https://media.example.test/original.pdf"})
        mapping = json.loads(self.ledger.read_text())["mappings"][0]
        self.write_snapshot([{**mapping, "url": "https://media.example.test/changed.pdf"}])
        before = self.ledger.read_bytes()
        with self.assertRaisesRegex(ClientError, "conflitto"):
            apply_media_plan(plan_media(self.manifest, self.snapshot), self.manifest, self.snapshot,
                             self.ledger, uploader=lambda *_: self.fail("Unexpected upload"))
        self.assertEqual(self.ledger.read_bytes(), before)

    def test_inconsistent_audit_blocks_replay_without_changes(self):
        plan = plan_media(self.manifest, self.snapshot)
        apply_media_plan(plan, self.manifest, self.snapshot, self.ledger,
                         uploader=lambda *_: {"id": 71, "url": "https://media.example.test/doc.pdf"})
        original = json.loads(self.ledger.read_text())
        for mutate in (lambda d: d["audit"].append(dict(d["audit"][0])),
                       lambda d: d["audit"][0].update(sha256="0" * 64),
                       lambda d: d["mappings"].clear()):
            data = json.loads(json.dumps(original))
            mutate(data)
            self.ledger.write_text(json.dumps(data))
            before = self.ledger.read_bytes()
            with self.assertRaisesRegex(ClientError, "Mapping/audit media non validi"):
                apply_media_plan(plan, self.manifest, self.snapshot, self.ledger,
                                 uploader=lambda *_: self.fail("Unexpected upload"))
            self.assertEqual(self.ledger.read_bytes(), before)

    def test_target_bound_ledger_rejects_another_installation(self):
        site = "https://example.test/staging"
        uploader = lambda *_: {"id": 71, "url": "https://example.test/staging/uploads/doc.pdf"}
        uploader.target = Target(site, site, site + "/wp-json", "https://example.test")
        plan = plan_media(self.manifest, self.snapshot)
        apply_media_plan(plan, self.manifest, self.snapshot, self.ledger, uploader=uploader)
        self.assertEqual(json.loads(self.ledger.read_text())["version"], 2)
        uploader.target = Target("https://example.test/other", "https://example.test/other",
                                 "https://example.test/other/wp-json", "https://example.test")
        with self.assertRaisesRegex(ClientError, "target diverso"):
            apply_media_plan(plan, self.manifest, self.snapshot, self.ledger, uploader=uploader)

    def test_storage_probe_failure_blocks_upload_and_cleans_up(self):
        plan = plan_media(self.manifest, self.snapshot)
        with patch("camalanca.media_apply.os.replace", side_effect=OSError("fixture failure")):
            with self.assertRaisesRegex(ClientError, "Persistenza atomica"):
                apply_media_plan(plan, self.manifest, self.snapshot, self.ledger,
                                 uploader=lambda *_: self.fail("Upload after failed probe"))
        self.assertEqual(list(self.ledger.parent.iterdir()), [])

    def test_ambiguous_intent_cannot_recover_different_bytes(self):
        plan = plan_media(self.manifest, self.snapshot)
        def interrupted(*_):
            raise TimeoutError()
        with self.assertRaises(ClientError):
            apply_media_plan(plan, self.manifest, self.snapshot, self.ledger, uploader=interrupted)
        original = self.ledger.read_bytes()
        (self.root / "sample.pdf").write_bytes(b"%PDF-1.7\nDifferent fixture\n")
        changed = plan_media(self.manifest, self.snapshot)["items"][0]["media"]
        self.write_snapshot([{k: changed[k] for k in ("source_id", "sha256", "mime", "alt", "caption", "rights", "source")}
                             | {"id": 72, "url": "https://media.example.test/other.pdf"}])
        with self.assertRaisesRegex(ClientError, "Hash dell'intento"):
            apply_media_plan(plan_media(self.manifest, self.snapshot), self.manifest, self.snapshot,
                             self.ledger, uploader=lambda *_: self.fail("Unexpected upload"))
        self.assertEqual(self.ledger.read_bytes(), original)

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

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

from camalanca.client import Target
from camalanca.media_apply import apply_media_plan
from camalanca.media_plan import plan_media
from camalanca.media_metadata import attachment_snapshot, media_description
from camalanca.media_rest import WordPressMediaInventory, WordPressMediaUploader


class WordPressMediaApplyIntegrationTest(unittest.TestCase):
    def test_rest_uploader_completes_apply_and_persists_mapping_and_audit(self):
        wordpress = "https://staging.example.test/review"
        target = Target(wordpress, wordpress, wordpress + "/wp-json",
                        "https://staging.example.test")
        identity = {"url": wordpress, "home": wordpress, "namespaces": ["wp/v2"]}
        account = {"username": "reviewer", "capabilities": {"upload_files": True}}
        specifications = [
            (200, identity),
            (200, account),
            (201, {"id": 71, "source_url": "https://staging.example.test/uploads/doc.pdf"}),
        ]
        connections = []

        def connect(host, port, *, timeout):
            status, body = specifications[len(connections)]
            connection = Mock()
            response = connection.getresponse.return_value
            response.status = status
            response.getheaders.return_value = [("Content-Type", "application/json")]
            response.read.return_value = json.dumps(body).encode("utf-8")
            connections.append(connection)
            return connection

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            payload = b"%PDF-1.7\nSynthetic integration fixture\n"
            (root / "sample.pdf").write_bytes(payload)
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"media": [{
                "source_id": "doc.synthetic.1", "file": "sample.pdf", "alt": "",
                "caption": "Synthetic caption", "rights": "reviewed fixture",
                "source": "synthetic test source",
            }]}), encoding="utf-8")
            snapshot = root / "snapshot.json"
            snapshot.write_text('{"media": []}', encoding="utf-8")
            ledger = root / "private" / "media-ledger.json"
            ledger.parent.mkdir()
            uploader = WordPressMediaUploader(
                target, lambda: ("reviewer", "mock password"), connect=connect)

            result = apply_media_plan(plan_media(manifest, snapshot), manifest,
                                      snapshot, ledger, uploader=uploader)

            self.assertEqual((result["state"], result["items"][0]["state"],
                              result["items"][0]["attachment_id"]),
                             ("complete", "created", 71))
            self.assertEqual(len(connections), 3)
            self.assertEqual(connections[0].request.call_args.args[0], "GET")
            self.assertEqual(connections[1].request.call_args.args[0], "GET")
            upload_request = connections[2].request.call_args
            self.assertEqual(upload_request.args[0], "POST")
            self.assertIn(b"Synthetic caption", upload_request.kwargs["body"])
            self.assertIn(b"reviewed fixture", upload_request.kwargs["body"])
            self.assertIn(payload, upload_request.kwargs["body"])

            persisted = json.loads(ledger.read_text(encoding="utf-8"))
            mapping = persisted["mappings"][0]
            self.assertIn(media_description(mapping).encode("utf-8"), upload_request.kwargs["body"])
            observed = {"id": 71, "source_url": mapping["url"], "mime_type": mapping["mime"],
                        "description": {"raw": media_description(mapping)},
                        "caption": {"raw": mapping["caption"]}, "alt_text": mapping["alt"]}
            reconstructed = attachment_snapshot([observed], [mapping], origin="https://staging.example.test")
            responses = [identity, account, [observed]]
            inventory_requests = []

            def inventory_connect(host, port, *, timeout):
                connection = Mock()
                response = connection.getresponse.return_value
                response.status = 200
                response.getheaders.return_value = [
                    ("Content-Type", "application/json"), ("X-WP-Total", "1"), ("X-WP-TotalPages", "1")]
                response.read.return_value = json.dumps(responses[len(inventory_requests)]).encode()
                inventory_requests.append(connection)
                return connection

            reader = WordPressMediaInventory(target, lambda: ("reviewer", "mock password"),
                                             connect=inventory_connect)
            self.assertEqual(reader.collect([mapping]), reconstructed)
            self.assertEqual([c.request.call_args.args[0] for c in inventory_requests], ["GET"] * 3)
            snapshot.write_text(json.dumps(reconstructed), encoding="utf-8")
            self.assertEqual(plan_media(manifest, snapshot)["items"][0]["action"], "reuse")
            self.assertEqual((persisted["mappings"][0]["id"],
                              persisted["mappings"][0]["source_id"],
                              persisted["audit"][0]["state"]),
                             (71, "doc.synthetic.1", "complete"))

        for connection in connections:
            connection.close.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()

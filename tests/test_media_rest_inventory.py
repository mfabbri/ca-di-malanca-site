import json
import unittest
from unittest.mock import Mock
from urllib.parse import parse_qs, urlsplit

from camalanca.client import ClientError, Target
from camalanca.media_metadata import media_description
from camalanca.media_rest import WordPressMediaInventory


class MediaRestInventoryTest(unittest.TestCase):
    def setUp(self):
        site = "https://staging.example.test/review"
        self.target = Target(site, site, site + "/wp-json", "https://staging.example.test",
                             per_page=1, max_pages=3)
        self.identity = {"url": site, "home": site, "namespaces": ["wp/v2"]}
        self.account = {"username": "reviewer", "capabilities": {"upload_files": True}}
        self.media = dict(source_id="sample", sha256="a" * 64, mime="application/pdf",
                          alt="", caption="Sample", rights="fixture", source="fixture")
        self.record = dict(id=42, source_url="https://staging.example.test/uploads/sample.pdf",
                           mime_type="application/pdf", alt_text="", caption={"raw": "Sample"},
                           description={"raw": media_description(self.media)})
        self.connect = Mock()
        self.reader = WordPressMediaInventory(self.target, lambda: ("reviewer", "fixture"),
                                              connect=self.connect)

    def response(self, body, headers=()):
        connection = Mock()
        response = connection.getresponse.return_value
        response.status = 200
        response.getheaders.return_value = [("Content-Type", "application/json"), *headers]
        response.read.side_effect = lambda limit: json.dumps(body).encode()[:limit]
        return connection

    def prepare(self, *pages):
        connections = [self.response(self.identity), self.response(self.account)]
        for records, total, count in pages:
            connections.append(self.response(records, [
                ("X-WP-Total", str(total)), ("X-WP-TotalPages", str(count))]))
        self.connect.side_effect = connections
        return connections

    def test_paginated_get_produces_validated_snapshot(self):
        connections = self.prepare(([{"id": 3, "description": {"raw": "other"}}], 2, 2),
                                   ([self.record], 2, 2))
        result = self.reader.collect([self.media])
        self.assertEqual(result["media"][0]["id"], 42)
        requests = [connection.request.call_args for connection in connections]
        self.assertEqual([request.args[0] for request in requests], ["GET"] * 4)
        for number, request in enumerate(requests[2:], 1):
            query = parse_qs(urlsplit(request.args[1]).query)
            self.assertEqual(query["rest_route"], ["/wp/v2/media"])
            self.assertEqual(query["page"], [str(number)])
            self.assertEqual(query["context"], ["edit"])
            self.assertEqual(query["orderby"], ["id"])
        for connection in connections:
            connection.close.assert_called_once_with()

    def test_empty_inventory(self):
        self.prepare(([], 0, 0))
        self.assertEqual(self.reader.collect([]), {"media": []})

    def test_changed_totals_duplicate_ids_and_metadata_drift_fail(self):
        for pages in (
            (([{"id": 3, "description": {"raw": "other"}}], 2, 2), ([self.record], 3, 3)),
            (([self.record], 2, 2), ([self.record], 2, 2)),
            (([{**self.record, "alt_text": "changed"}], 1, 1),),
            (([], 1, 1),),
            (([self.record], 4, 4),),
        ):
            with self.subTest(pages=pages):
                self.prepare(*pages)
                with self.assertRaises(ClientError):
                    self.reader.collect([self.media])
                self.reader._verified = False
                self.reader._authorization = None

    def test_invalid_headers_and_duplicate_expected_fail(self):
        with self.assertRaises(ClientError):
            self.reader.collect([self.media, self.media])
        self.connect.assert_not_called()
        self.prepare(([self.record], 1, 1))
        original = self.reader._pagination
        with self.assertRaises(ClientError):
            original([("X-WP-Total", "1"), ("X-WP-Total", "1"), ("X-WP-TotalPages", "1")])
        with self.assertRaises(ClientError):
            original([("X-WP-Total", "-1"), ("X-WP-TotalPages", "1")])

    def test_reader_rejects_writes(self):
        with self.assertRaises(ClientError):
            self.reader._request("POST", "/wp/v2/media")
        self.connect.assert_not_called()


if __name__ == "__main__":
    unittest.main()

import json
import unittest
from unittest.mock import Mock
from urllib.parse import parse_qs, urlsplit

from camalanca.client import ClientError, Target
from camalanca.media_rest import WordPressMediaUploader


class WordPressMediaUploaderTest(unittest.TestCase):
    def setUp(self):
        wordpress = "https://staging.example.test/review"
        self.target = Target(wordpress, wordpress, wordpress + "/wp-json",
                             "https://staging.example.test")
        self.identity = {"url": wordpress, "home": wordpress, "namespaces": ["wp/v2"]}
        self.account = {"username": "reviewer", "capabilities": {"upload_files": True}}
        self.credentials = Mock(return_value=("reviewer", "mock password"))
        self.connect = Mock()
        self.uploader = WordPressMediaUploader(self.target, self.credentials, connect=self.connect)

    def respond(self, *specifications):
        connections = []
        for status, body, content_type in specifications:
            connection = Mock()
            response = connection.getresponse.return_value
            response.status = status
            response.getheaders.return_value = [("Content-Type", content_type)]
            response.read.side_effect = lambda size, data=json.dumps(body).encode(): data[:size]
            connections.append(connection)
        self.connect.side_effect = connections
        return connections

    def test_upload_verifies_target_and_account_then_posts_multipart(self):
        connections = self.respond(
            (200, self.identity, "application/json"),
            (200, self.account, "application/json"),
            (201, {"id": 71, "source_url": "https://staging.example.test/uploads/doc.pdf"},
             "application/json; charset=UTF-8"),
        )
        result = self.uploader(b"%PDF-1.7 synthetic", {
            "filename": "doc.pdf", "mime": "application/pdf", "alt": "",
            "caption": "Synthetic caption", "rights": "reviewed fixture",
        })
        self.assertEqual(result, {
            "id": 71, "url": "https://staging.example.test/uploads/doc.pdf",
        })
        self.assertEqual([self.connect.call_args_list[i].args for i in range(3)],
                         [("staging.example.test", 443)] * 3)
        requests = [connection.request.call_args for connection in connections]
        self.assertEqual([request.args[0] for request in requests], ["GET", "GET", "POST"])
        self.assertEqual([parse_qs(urlsplit(request.args[1]).query)["rest_route"][0]
                          for request in requests], ["/", "/wp/v2/users/me", "/wp/v2/media"])
        self.assertEqual(parse_qs(urlsplit(requests[1].args[1]).query)["_fields"],
                         ["username,capabilities"])
        self.assertNotIn("Authorization", requests[0].kwargs["headers"])
        self.assertEqual(requests[1].kwargs["headers"]["Authorization"],
                         "Basic cmV2aWV3ZXI6bW9ja3Bhc3N3b3Jk")
        self.assertEqual(requests[2].kwargs["headers"]["Authorization"],
                         "Basic cmV2aWV3ZXI6bW9ja3Bhc3N3b3Jk")
        self.assertIn(b"Synthetic caption", requests[2].kwargs["body"])
        self.assertIn(b"reviewed fixture", requests[2].kwargs["body"])
        self.assertIn(b"%PDF-1.7 synthetic", requests[2].kwargs["body"])
        for connection in connections:
            connection.close.assert_called_once_with()

    def test_target_identity_mismatch_stops_before_upload(self):
        self.respond((200, {**self.identity, "home": "https://other.example.test"}, "application/json"))
        with self.assertRaisesRegex(ClientError, "Identità WordPress"):
            self.uploader(b"data", {"filename": "doc.pdf", "mime": "application/pdf"})
        self.assertEqual(self.connect.call_count, 1)

    def test_protected_index_requires_identity_before_any_upload(self):
        connections = self.respond(
            (401, {"code": "rest_not_logged_in"}, "application/json"),
            (200, self.identity, "application/json"), (200, self.account, "application/json"),
            (201, {"id": 71, "source_url": "https://staging.example.test/uploads/doc.pdf"},
             "application/json"),
        )
        self.uploader(b"data", {"filename": "doc.pdf", "mime": "application/pdf"})
        requests = [connection.request.call_args for connection in connections]
        self.assertNotIn("Authorization", requests[0].kwargs["headers"])
        self.assertTrue(all("Authorization" in request.kwargs["headers"] for request in requests[1:]))
        self.assertEqual([request.args[0] for request in requests], ["GET", "GET", "GET", "POST"])

    def test_protected_index_mismatch_clears_credentials_and_never_posts(self):
        self.respond((401, {"code": "rest_not_logged_in"}, "application/json"),
                     (200, {**self.identity, "home": "https://other.example.test"}, "application/json"))
        with self.assertRaisesRegex(ClientError, "Identità WordPress"):
            self.uploader(b"data", {"filename": "doc.pdf", "mime": "application/pdf"})
        self.assertEqual(self.connect.call_count, 2)
        self.assertIsNone(self.uploader._authorization)

    def test_missing_upload_capability_stops_before_post(self):
        self.respond((200, self.identity, "application/json"),
                     (200, {"username": "reviewer", "capabilities": {"upload_files": 1}},
                      "application/json"))
        with self.assertRaisesRegex(ClientError, "upload_files"):
            self.uploader(b"data", {"filename": "doc.pdf", "mime": "application/pdf"})
        self.assertEqual(self.connect.call_count, 2)

    def test_redirect_and_off_target_media_url_are_rejected(self):
        connections = self.respond(
            (200, self.identity, "application/json"), (200, self.account, "application/json"),
            (302, {}, "application/json"),
        )
        connections[-1].getresponse.return_value.getheaders.return_value = [
            ("Location", "https://other.example.test/media"),
        ]
        with self.assertRaisesRegex(ClientError, "Redirect"):
            self.uploader(b"data", {"filename": "doc.pdf", "mime": "application/pdf"})
        self.assertEqual(self.connect.call_count, 3)

        self.connect.reset_mock()
        self.uploader = WordPressMediaUploader(self.target, self.credentials, connect=self.connect)
        self.respond((200, self.identity, "application/json"), (200, self.account, "application/json"),
                     (201, {"id": 71, "source_url": "https://other.example.test/doc.pdf"},
                      "application/json"))
        with self.assertRaisesRegex(ClientError, "non coerente"):
            self.uploader(b"data", {"filename": "doc.pdf", "mime": "application/pdf"})

    def test_invalid_metadata_is_rejected_before_credentials_or_network(self):
        with self.assertRaisesRegex(ClientError, "Metadati"):
            self.uploader(b"data", {
                "filename": "doc.pdf", "mime": "application/pdf", "caption": "bad\nvalue",
            })
        self.credentials.assert_not_called()
        self.connect.assert_not_called()

    def test_response_url_with_query_or_fragment_is_rejected(self):
        for suffix in ("?redirect=1", "#section"):
            self.connect.reset_mock()
            self.uploader = WordPressMediaUploader(self.target, self.credentials, connect=self.connect)
            self.respond(
                (200, self.identity, "application/json"), (200, self.account, "application/json"),
                (201, {"id": 71, "source_url": "https://staging.example.test/doc.pdf" + suffix},
                 "application/json"),
            )
            with self.subTest(suffix=suffix), self.assertRaisesRegex(ClientError, "non coerente"):
                self.uploader(b"data", {"filename": "doc.pdf", "mime": "application/pdf"})


if __name__ == "__main__":
    unittest.main()

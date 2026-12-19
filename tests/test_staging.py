import json
import socket
import ssl
import unittest
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlsplit

from camalanca.client import ClientError, Target
from camalanca.staging import verify_staging, verify_staging_page


class StagingTest(unittest.TestCase):
    def setUp(self):
        wordpress = "https://staging.example.test/review"
        self.target = Target(wordpress, wordpress, wordpress + "/wp-json",
                             "https://staging.example.test", per_page=2, max_pages=2)
        self.identity = {"url": wordpress, "home": wordpress, "namespaces": ["wp/v2"]}
        self.account = {"username": "reviewer", "capabilities": {"edit_pages": True}}
        self.credentials = Mock(return_value=("reviewer", "mock password"))
        self.connect = Mock()
        self.timeline = Mock()
        self.timeline.attach_mock(self.connect, "connect")
        self.timeline.attach_mock(self.credentials, "credentials")

    def respond(self, *specifications):
        connections = []
        for status, headers, body in specifications:
            connection = Mock()
            response = connection.getresponse.return_value
            response.status = status
            response.getheaders.return_value = headers
            response.read.side_effect = (
                body if isinstance(body, Exception)
                else lambda size, data=body: data[:size]
            )
            connections.append(connection)
        self.connect.side_effect = connections
        return connections

    @staticmethod
    def success(body, *headers):
        return 200, [("Content-Type", "application/json"), *headers], json.dumps(body).encode()

    def verify(self, page_id=7):
        return verify_staging(self.target, page_id, self.credentials, connect=self.connect)

    def test_reads_only_staging_and_returns_redacted_summary(self):
        connections = self.respond(
            self.success(self.identity), self.success(self.account),
            self.success([{"id": 7}], ("X-WP-TotalPages", "500")),
            self.success({"id": 7, "content": {"raw": "private text"}}),
        )
        self.assertEqual(self.verify(), {
            "identity": "matched", "authentication": "matched", "edit_pages": True,
            "pages_list_count": 1, "page_read": "verified",
        })
        self.assertEqual([call[0] for call in self.timeline.mock_calls],
                         ["connect", "credentials", "connect", "connect", "connect"])
        routes = []
        for index, connection in enumerate(connections):
            self.assertEqual(self.connect.call_args_list[index].args, ("staging.example.test", 443))
            self.assertEqual(self.connect.call_args_list[index].kwargs, {"timeout": 10})
            connection.request.assert_called_once()
            method, path = connection.request.call_args.args
            headers = connection.request.call_args.kwargs["headers"]
            self.assertEqual(method, "GET")
            self.assertEqual(urlsplit(path).path, "/review/")
            routes.append(parse_qs(urlsplit(path).query))
            if index:
                self.assertEqual(headers["Authorization"], "Basic cmV2aWV3ZXI6bW9ja3Bhc3N3b3Jk")
            else:
                self.assertNotIn("Authorization", headers)
            connection.close.assert_called_once_with()
        self.assertEqual([query["rest_route"][0] for query in routes], [
            "/", "/wp/v2/users/me", "/wp/v2/pages", "/wp/v2/pages/7",
        ])
        self.assertEqual(routes[1]["_fields"], ["username,capabilities"])
        self.assertEqual(routes[2]["page"], ["1"])
        self.assertEqual(routes[2]["per_page"], ["1"])
        self.assertEqual(routes[2]["_fields"], ["id"])
        self.assertEqual(routes[3]["_fields"], ["id,content.raw"])

    def test_custody_failure_is_redacted_before_authentication(self):
        self.respond(self.success(self.identity))
        self.credentials.side_effect = RuntimeError("private detail")
        with self.assertRaisesRegex(ClientError, "Lettura della credenziale") as caught:
            self.verify()
        self.assertNotIn("private detail", str(caught.exception))
        self.connect.assert_called_once()

    def test_protected_index_uses_scoped_authentication(self):
        denied = (401, [("Content-Type", "application/json")],
                  b'{"code":"rest_not_logged_in"}')
        connections = self.respond(
            denied, self.success(self.identity), self.success(self.account),
            self.success([{"id": 7}]), self.success({"id": 7, "content": {"raw": "fixture"}}),
        )
        self.assertEqual(self.verify()["authentication"], "matched")
        self.assertNotIn("Authorization", connections[0].request.call_args.kwargs["headers"])
        for connection in connections[1:]:
            self.assertIn("Authorization", connection.request.call_args.kwargs["headers"])
        self.assertEqual(self.credentials.call_count, 1)

    def test_protected_index_mismatch_stops_before_account(self):
        denied = (401, [("Content-Type", "application/json")],
                  b'{"code":"rest_not_logged_in"}')
        self.respond(denied, self.success({**self.identity, "home": "https://other.example.test"}))
        with self.assertRaisesRegex(ClientError, "Identità WordPress"):
            self.verify()
        self.assertEqual(self.connect.call_count, 2)

    def test_other_unauthorized_responses_never_load_credentials(self):
        for headers, body in (([("Content-Type", "text/html")], b"<html>"),
                              ([("Content-Type", "application/json")], b'{"code":"other"}')):
            with self.subTest(headers=headers):
                self.connect.reset_mock()
                self.respond((401, headers, body))
                with self.assertRaises(ClientError):
                    self.verify()
                self.credentials.assert_not_called()
                self.connect.assert_called_once()

    def test_invalid_credential_pair_stops_before_authentication(self):
        for pair in ("ab", {"a": "b", "c": "d"}, ("a",), ("a", 7)):
            with self.subTest(pair=pair):
                self.connect.reset_mock()
                self.respond(self.success(self.identity))
                self.credentials.return_value = pair
                with self.assertRaisesRegex(ClientError, "Credenziale staging non valida"):
                    self.verify()
                self.connect.assert_called_once()

    def test_invalid_sample_stops_before_reading_page(self):
        for sample in ({"id": 7}, [{"id": True}], [{"id": 7}, {"id": 8}]):
            with self.subTest(sample=sample):
                self.connect.reset_mock()
                self.respond(self.success(self.identity), self.success(self.account), self.success(sample))
                with self.assertRaises(ClientError):
                    self.verify()
                self.assertEqual(self.connect.call_count, 3)

    def test_invalid_page_id_fails_before_network_or_credentials(self):
        with self.assertRaises(ClientError):
            self.verify(True)
        self.connect.assert_not_called()
        self.credentials.assert_not_called()

    def test_wrong_identity_fails_before_loading_credentials(self):
        self.respond(self.success({**self.identity, "home": "https://other.example.test"}))
        with self.assertRaisesRegex(ClientError, "Identità WordPress"):
            self.verify()
        self.connect.assert_called_once()
        self.credentials.assert_not_called()

    def test_redirect_is_never_followed_even_when_authenticated(self):
        for responses in ([], [self.success(self.identity)],
                          [self.success(self.identity), self.success(self.account)]):
            with self.subTest(request_number=len(responses) + 1):
                self.connect.reset_mock()
                self.credentials.reset_mock()
                connections = self.respond(*responses, (302, [("Location", "https://other.example.test")], b""))
                with self.assertRaisesRegex(ClientError, "Redirect"):
                    self.verify()
                self.assertEqual(self.connect.call_count, len(connections))
                self.assertEqual(self.credentials.call_count, int(bool(responses)))
                connections[-1].getresponse.return_value.read.assert_not_called()
                connections[-1].close.assert_called_once_with()

    def test_account_mismatch_or_missing_capability_stops_page_reads(self):
        for account, error in (
            ({**self.account, "username": "different"}, "Identità dell.account"),
            ({**self.account, "capabilities": {"edit_pages": 1}}, "Capability edit_pages"),
        ):
            with self.subTest(error=error):
                self.connect.reset_mock()
                self.respond(self.success(self.identity), self.success(account))
                with self.assertRaisesRegex(ClientError, error):
                    self.verify()
                self.assertEqual(self.connect.call_count, 2)

    def test_invalid_http_bodies_are_rejected_and_connection_closed(self):
        json_header = ("Content-Type", "application/json")
        for headers, body, error in (
            ([("Content-Type", "text/html")], b"<html>", "non JSON"),
            ([json_header, json_header], b"{}", "duplicati"),
            ([json_header, ("Content-Length", "2"), ("content-length", "2")], b"{}", "duplicati"),
            ([json_header, ("Content-Length", "2, 2")], b"{}", "Lunghezza"),
            ([json_header, ("Content-Length", "3")], b"{}", "Lunghezza"),
            ([json_header], b'{"a":1,"a":2}', "JSON staging non valido"),
            ([json_header], b" " * 33, "oltre il limite"),
            ([json_header], TimeoutError("private detail"), "Timeout HTTPS"),
        ):
            with self.subTest(error=error), patch("camalanca.staging._MAX_JSON_BYTES", 32):
                self.connect.reset_mock()
                connection, = self.respond((200, headers, body))
                with self.assertRaisesRegex(ClientError, error) as caught:
                    self.verify()
                self.assertNotIn("private detail", str(caught.exception))
                self.connect.assert_called_once()
                self.credentials.assert_not_called()
                connection.close.assert_called_once_with()

    def test_close_failure_does_not_replace_request_error(self):
        connection, = self.respond((302, [], b""))
        connection.close.side_effect = OSError("private detail")
        with self.assertRaisesRegex(ClientError, "Redirect"):
            self.verify()
        self.credentials.assert_not_called()

    def test_selected_page_check_never_lists_other_pages(self):
        connections = self.respond(self.success(self.identity), self.success(self.account),
                                   self.success({"id": 7, "content": {"raw": "fixture"}}))
        result = verify_staging_page(self.target, 7, self.credentials, connect=self.connect)
        self.assertEqual(result["page_read"], "verified")
        routes = [parse_qs(urlsplit(c.request.call_args.args[1]).query)["rest_route"][0]
                  for c in connections]
        self.assertEqual(routes, ["/", "/wp/v2/users/me", "/wp/v2/pages/7"])

    def test_selected_page_check_rejects_invalid_id_before_network(self):
        for page_id in (0, -1, True, 2**63):
            with self.assertRaises(ClientError):
                verify_staging_page(self.target, page_id, self.credentials, connect=self.connect)
        self.connect.assert_not_called()
        self.credentials.assert_not_called()

    def test_transport_errors_identify_phase_without_private_details(self):
        failures = ((ssl.SSLError("private detail"), "TLS"),
                    (socket.gaierror("private detail"), "DNS"),
                    (OSError("private detail"), "I/O"),
                    (b'\xff', "UTF-8"), (b'{broken', "formato"))
        for preceding, phase in (([], "index"), ([self.success(self.identity)], "account")):
            for failure, category in failures:
                with self.subTest(phase=phase, category=category):
                    self.connect.reset_mock()
                    if isinstance(failure, Exception):
                        self.connect.side_effect = [*self.respond(*preceding), failure]
                    else:
                        self.respond(*preceding, (200, [("Content-Type", "application/json")], failure))
                    with self.assertRaises(ClientError) as caught:
                        self.verify()
                    self.assertIn(phase, str(caught.exception))
                    self.assertIn(category, str(caught.exception))
                    self.assertNotIn("private detail", str(caught.exception))
                    self.assertEqual(self.connect.call_count, len(preceding) + 1)


if __name__ == "__main__":
    unittest.main()

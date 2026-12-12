"""Fixture sintetiche; nessuna richiesta reale o credenziale locale."""
from contextlib import redirect_stdout, redirect_stderr
from dataclasses import replace
import io
import json
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from camalanca.cli import main
from camalanca.client import Client, ClientError, FixtureTransport, Response, Target, load_target


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config/editorial.example.json"
FIXTURES = ROOT / "tests/fixtures/editorial-http.json"


class StubHTTP:
    def __init__(self, target, responses):
        self.target = target
        self.responses = list(responses)
        self.calls = []

    def get(self, url, *, timeout):
        self.calls.append((url, timeout))
        result = self.responses.pop(0)
        if isinstance(result, Exception):
            raise result
        status, headers, body, destination = result
        return Response(status, headers, body, destination or url)


class EditorialTests(unittest.TestCase):
    def setUp(self):
        self.network = patch.object(socket, "create_connection", side_effect=AssertionError("Network forbidden"))
        self.network.start()
        self.addCleanup(self.network.stop)
        self.target = load_target(CONFIG, "staging")
        self.identity = {"url": self.target.wordpress_url, "home": self.target.home_url,
                         "namespaces": ["wp/v2"]}

    def client(self, *responses):
        transport = StubHTTP(self.target, [(200, {}, self.identity, None), *responses])
        return Client(self.target, transport), transport

    def test_doctor_fixture_reports_limits(self):
        client = Client(self.target, FixtureTransport(FIXTURES, self.target))
        result = client.doctor()
        self.assertEqual(result["identity"], "matched")
        self.assertEqual(result["authentication"], "not_verified")
        self.assertEqual(result["live_integration"], "not_tested")

    def test_list_reads_every_fixture_page(self):
        client = Client(self.target, FixtureTransport(FIXTURES, self.target))
        self.assertEqual([p["id"] for p in client.pages_list()], [41, 42, 43])

    def test_get_fixture_preserves_raw_gutenberg(self):
        client = Client(self.target, FixtureTransport(FIXTURES, self.target))
        self.assertIn("<!-- wp:paragraph -->", client.pages_get(42)["content"]["raw"])

    def test_config_rejects_unsafe_urls(self):
        for url in ("http://staging.example.test", "https://user:secret@example.test",
                    "https://example.test/?secret=value", "https://example.test/#part",
                    "https://example.test:0", "https://example.test:bad", "https://example.test/../private",
                    "https://example.test/%2e%2e", "https://example.test\\@other.test", "https://example.test/\n",
                    "https://example.test/museum//archive", "https://example.test/?", "https://example.test/#"):
            with self.subTest(url=url), self.assertRaises(ClientError):
                replace(self.target, wordpress_url=url)

    def test_config_requires_matching_origin_and_rest_path(self):
        for change in ({"rest_url": "https://other.example.test/wp-json"},
                       {"rest_url": self.target.wordpress_url + "/another"},
                       {"allowed_origin": "https://staging.example.test/path"},
                       {"home_url": "https://production.example.test"}):
            with self.subTest(change=change), self.assertRaises(ClientError):
                replace(self.target, **change)

    def test_limits_are_finite_and_bounded(self):
        for field, values in (("timeout_seconds", [0, -1, 61, True, float("nan"), float("inf"), 10**400]),
                              ("per_page", [0, 101, True, "20"]),
                              ("max_pages", [0, 101, 2.5])):
            for value in values:
                with self.subTest(field=field, value=value), self.assertRaises(ClientError):
                    replace(self.target, **{field: value})

    def test_missing_environment(self):
        with self.assertRaises(ClientError):
            load_target(CONFIG, "unknown")

    def test_config_rejects_credentials_and_unknown_keys(self):
        data = json.loads(CONFIG.read_text())
        data["environments"]["staging"]["password"] = "synthetic-secret"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "config.json"
            path.write_text(json.dumps(data))
            with self.assertRaises(ClientError) as error:
                load_target(path, "staging")
        self.assertNotIn("synthetic-secret", str(error.exception))

    def test_identity_mismatch_stops_before_pages(self):
        self.identity["home"] = "https://wrong.example.test"
        client, transport = self.client()
        with self.assertRaises(ClientError):
            client.pages_list()
        self.assertEqual(len(transport.calls), 1)

    def test_missing_or_malformed_namespace(self):
        for namespaces in ([], "wp/v2", None, ["wp/v2", {}]):
            self.identity["namespaces"] = namespaces
            client, _ = self.client()
            with self.subTest(namespaces=namespaces), self.assertRaises(ClientError):
                client.doctor()

    def test_doctor_invalidates_previous_verification(self):
        client, transport = self.client((200, {}, {"url": "unexpected"}, None))
        client.doctor()
        with self.assertRaises(ClientError):
            client.doctor()
        self.assertFalse(client.verified)
        self.assertEqual(len(transport.calls), 2)

    def test_redirect_is_never_followed(self):
        for status, destination in ((302, None), (200, "https://other.example.test")):
            client, transport = self.client((status, {}, {}, destination))
            with self.subTest(status=status), self.assertRaises(ClientError):
                client.pages_get(42)
            self.assertEqual(len(transport.calls), 2)

    def test_http_errors_do_not_echo_remote_body(self):
        for status in (204, 206, 401, 403, 404, 500):
            client, transport = self.client((status, {}, {"message": "synthetic-secret"}, None))
            with self.subTest(status=status), self.assertRaises(ClientError) as error:
                client.pages_get(42)
            self.assertNotIn("synthetic-secret", str(error.exception))
            self.assertEqual(len(transport.calls), 2)

    def test_timeout_and_transport_error_are_not_retried(self):
        for failure in (TimeoutError("synthetic-secret"), OSError("synthetic-secret")):
            client, transport = self.client(failure)
            with self.subTest(failure=type(failure)), self.assertRaises(ClientError) as error:
                client.pages_get(42)
            self.assertNotIn("synthetic-secret", str(error.exception))
            self.assertEqual(len(transport.calls), 2)
            self.assertEqual(transport.calls[-1][1], self.target.timeout_seconds)

    def test_id_must_be_positive_integer_before_any_request(self):
        for value in (0, -1, True, "42", 2**63):
            client, transport = self.client()
            with self.subTest(value=value), self.assertRaises(ClientError):
                client.pages_get(value)
            self.assertEqual(transport.calls, [])

    def test_page_identity_and_response_shape(self):
        for body in ({"id": 99}, {"id": True}, [], None):
            client, _ = self.client((200, {}, body, None))
            with self.subTest(body=body), self.assertRaises(ClientError):
                client.pages_get(42)

    def test_page_get_requires_raw_content_but_accepts_empty_page(self):
        for content in (None, {}, {"raw": None}, {"rendered": "<p>Example</p>"}):
            client, _ = self.client((200, {}, {"id": 42, "content": content}, None))
            with self.subTest(content=content), self.assertRaisesRegex(ClientError, "Gutenberg raw"):
                client.pages_get(42)
        client, _ = self.client((200, {}, {"id": 42, "content": {"raw": ""}}, None))
        self.assertEqual(client.pages_get(42)["content"]["raw"], "")

    def test_pagination_requires_bounded_consistent_total(self):
        for total in (None, "invalid", "11", "-1"):
            headers = {} if total is None else {"X-WP-TotalPages": total}
            client, transport = self.client((200, headers, [{"id": 1}], None))
            with self.subTest(total=total), self.assertRaises(ClientError):
                client.pages_list()
            self.assertEqual(len(transport.calls), 2)

    def test_pagination_rejects_extremely_long_total(self):
        client, transport = self.client((200, {"X-WP-TotalPages": "9" * 5000}, [], None))
        with self.assertRaises(ClientError):
            client.pages_list()
        self.assertEqual(len(transport.calls), 2)

    def test_pagination_rejects_ambiguous_header_names(self):
        client, transport = self.client((200, {"X-WP-TotalPages": "1",
                                                "x-wp-totalpages": "0"}, [], None))
        with self.assertRaises(ClientError):
            client.pages_list()
        self.assertEqual(len(transport.calls), 2)

    def test_changing_total_or_duplicate_ids_fail(self):
        for total, second_id in (("3", 2), ("2", 1)):
            client, transport = self.client(
                (200, {"X-WP-TotalPages": "2"}, [{"id": 1}], None),
                (200, {"X-WP-TotalPages": total}, [{"id": second_id}], None))
            with self.subTest(total=total), self.assertRaises(ClientError):
                client.pages_list()
            self.assertEqual(len(transport.calls), 3)

    def test_empty_collection(self):
        client, _ = self.client((200, {"X-WP-TotalPages": "0"}, [], None))
        self.assertEqual(client.pages_list(), [])

    def test_collection_shape_and_bounds(self):
        for total, body in (("0", [{"id": 1}]), ("1", []), ("1", {}), ("1", [None]),
                            ("1", [{"id": False}]), ("1", [{"id": n} for n in (1, 2, 3)])):
            client, _ = self.client((200, {"X-WP-TotalPages": total}, body, None))
            with self.subTest(body=body), self.assertRaises(ClientError):
                client.pages_list()

    def test_subdirectory_query_and_minimal_output(self):
        client, transport = self.client((200, {"X-WP-TotalPages": "1"},
                                          [{"id": 42, "content": "excluded", "unknown": "excluded"}], None))
        self.assertEqual(client.pages_list(), [{"id": 42}])
        request = urlsplit(transport.calls[-1][0])
        self.assertEqual(request.path, "/museum/wp-json/wp/v2/pages")
        self.assertEqual(parse_qs(request.query)["context"], ["edit"])
        self.assertNotIn("content", parse_qs(request.query)["_fields"][0])

    def test_no_extra_routes_or_identity_bypass(self):
        client, transport = self.client()
        for route in ("/wp/v2/pages", "/wp/v2/users", "//other.example.test", "/../wp/v2/pages"):
            with self.subTest(route=route), self.assertRaises(ClientError):
                client._get(route)
        self.assertEqual(transport.calls, [])

    def test_missing_fixture_has_no_network_fallback(self):
        client = Client(self.target, FixtureTransport(FIXTURES, self.target))
        with self.assertRaisesRegex(ClientError, "simulata mancante"):
            client.pages_get(999)

    def test_malformed_fixture_and_duplicate_request(self):
        for data in ({"responses": [{"path": "https://other.example.test"}]},
                     {"responses": [{"path": "/"}, {"path": "/"}]}, {},
                     {"responses": [{"path": "/", "query": []}]},
                     {"responses": [{"path": "/", "headers": None}]},
                     {"responses": [{"path": 123}]},
                     {"responses": [{"path": "/", "status": True}]},
                     {"responses": [{"path": "/", "error": "unexpected"}]},
                     {"responses": {}}, {"responses": ""},
                     {"responses": [{"path": "/", "url": 123}]}):
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "http.json"
                path.write_text(json.dumps(data))
                with self.subTest(data=data), self.assertRaises(ClientError):
                    FixtureTransport(path, self.target)

    def test_local_json_limits(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.json"
            for content, loader, message in (
                (b" " * 64_001 + CONFIG.read_bytes(), lambda: load_target(path, "staging"), "Configurazione"),
                (b" " * 2_000_001 + FIXTURES.read_bytes(), lambda: FixtureTransport(path, self.target), "Fixture"),
                (b"[" * 4000 + b"]" * 4000, lambda: load_target(path, "staging"), "Configurazione"),
                (b"[" * 4000 + b"]" * 4000, lambda: FixtureTransport(path, self.target), "Fixture"),
            ):
                path.write_bytes(content)
                with self.subTest(message=message, size=len(content)), self.assertRaisesRegex(ClientError, message):
                    loader()

    def test_json_inputs_reject_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "duplicate.json"
            config = CONFIG.read_text(encoding="utf-8").replace(
                '"timeout_seconds": 10', '"timeout_seconds": 0, "timeout_seconds": 10')
            path.write_text(config, encoding="utf-8")
            with self.assertRaises(ClientError):
                load_target(path, "staging")
            path.write_text('{"responses": [{"path": "/", "path": "/wp/v2/pages"}]}',
                            encoding="utf-8")
            with self.assertRaises(ClientError):
                FixtureTransport(path, self.target)

    def test_cli_commands(self):
        for command in (["doctor"], ["pages", "list"], ["pages", "get", "42"]):
            stdout = io.StringIO()
            with self.subTest(command=command), redirect_stdout(stdout):
                code = main(command + ["--config", str(CONFIG), "--fixtures", str(FIXTURES)])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(stdout.getvalue())["mode"], "offline")

    def test_cli_errors_have_nonzero_exit(self):
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main(["pages", "get", "0", "--config", str(CONFIG), "--fixtures", str(FIXTURES)])
        self.assertEqual(code, 1)
        self.assertNotIn("Traceback", stderr.getvalue())

    def test_cli_requires_explicit_fixture_file(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            main(["doctor", "--config", str(CONFIG)])
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()

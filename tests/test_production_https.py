import json
import unittest

from camalanca.client import ClientError
from camalanca.production_https import ProductionHTTPS


class Connection:
    def __init__(self, status=200, raw=b'{"ok":true}'):
        self.status, self.raw = status, raw
        self.requests = []
        self.closed = False

    def request(self, method, path, *, body, headers):
        self.requests.append((method, path, body, headers))

    def getresponse(self):
        return self

    def getheaders(self):
        return [("Content-Type", "application/json")]

    def read(self, limit):
        return self.raw[:limit]

    def close(self):
        self.closed = True


class ProductionHTTPSTest(unittest.TestCase):
    def setUp(self):
        self.conn = Connection()
        self.connections = []

        def connect(host, port, **kwargs):
            self.connections.append((host, port, kwargs))
            return self.conn

        self.transport = ProductionHTTPS("https://www.example.test/site", lambda: ("tester", "abc123"),
                                         connect=connect, context_factory=lambda: "simulated TLS context")
        self.root = "https://www.example.test/site/wp-json"

    def test_scoped_https_read(self):
        result = self.transport("GET", self.root + "/wp/v2/pages?context=edit&page=1", timeout=10)
        self.assertEqual(result.body, {"ok": True})
        self.assertEqual(self.connections[0][:2], ("www.example.test", 443))
        self.assertIn("context", self.connections[0][2])
        self.assertTrue(self.conn.closed)

    def test_rejects_other_targets_routes_and_method_override(self):
        for method, url in (("GET", "https://evil.example.test/site/wp-json/"),
                            ("GET", self.root + "/wp/v2/pages?_method=DELETE"),
                            ("GET", self.root + "/wp/v2/pages?context=edit&context=view"),
                            ("POST", self.root + "/wp/v2/pages"),
                            ("DELETE", self.root + "/wp/v2/pages/1")):
            with self.subTest(url=url), self.assertRaises(ClientError):
                self.transport(method, url, timeout=10)
        self.assertFalse(self.connections)

    def test_no_redirect_retry_or_unbounded_json(self):
        for status, raw in ((302, b""), (200, b'{"a":1,"a":2}'), (200, b"x" * 2_000_001)):
            self.conn = Connection(status, raw)
            before = len(self.connections)
            with self.assertRaises(ClientError):
                self.transport("GET", self.root + "/", timeout=10)
            self.assertEqual(len(self.connections), before + 1)
            self.assertTrue(self.conn.closed)

    def test_conditional_endpoint_only(self):
        self.transport("POST", self.root + "/camalanca/v1/draft-promotions",
                       body={"status": "draft", "target": "https://www.example.test/site"}, timeout=10)
        self.assertEqual(json.loads(self.conn.requests[0][2])["status"], "draft")
        with self.assertRaises(ClientError):
            self.transport("POST", self.root + "/camalanca/v1/draft-promotions",
                           body={"status": "publish", "target": "https://www.example.test/site"}, timeout=10)

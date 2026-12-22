import unittest

from camalanca.routing_diagnostics import trace, redact_url


class RoutingDiagnosticsTests(unittest.TestCase):
    base = "https://example.org/staging"

    def test_redirect_then_404_is_distinct_from_direct_404(self):
        def request(url):
            if "page_id" in url:
                return 302, "/staging/old/", ""
            return 404, None, '<body class="error404">'
        result = trace(self.base + "/?page_id=138", self.base, request)
        self.assertEqual(result["outcome"], "not_found")
        self.assertEqual([h["status"] for h in result["hops"]], [302, 404])
        direct = trace(self.base + "/old/", self.base, request)
        self.assertEqual(len(direct["hops"]), 1)

    def test_login_is_not_a_page_and_external_redirect_is_not_followed(self):
        login = trace(self.base + "/", self.base,
                      lambda _: (200, None, '<input type="password">'))
        self.assertEqual(login["outcome"], "login_required")
        result = trace(self.base + "/", self.base, lambda _: (302, "https://other.example/", ""))
        self.assertEqual(result["outcome"], "outside_scope")
        self.assertEqual(len(result["hops"]), 1)

    def test_redaction(self):
        self.assertEqual(redact_url(self.base + "/?page_id=138&preview=true&nonce=secret#token"),
                         self.base + "/?page_id=138&preview=true")

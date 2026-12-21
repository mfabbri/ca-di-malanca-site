from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

from camalanca.client import ClientError, Response
from camalanca.frozen_release import freeze_release
from camalanca.production import ProductionChannel
from camalanca.references import reconcile_promotion
from camalanca.release import release_manifest
from camalanca.verified_promotion import execute_verified_promotion, reconcile_verified_promotion
import test_references


class FakeProduction:
    def __init__(self):
        self.pages = [{"id": 12, "slug": "visit", "status": "publish",
                       "title": {"raw": "Visita"}, "content": {"raw": "Visita"}}]
        self.media = [{"id": 20, "source_url": "https://www.example.test/uploads/photo.jpg"}]
        self.receipts = {}
        self.posts = 0
        self.lost = False
        self.bad_account = False
        self.bad_page = False
        self.reject = False
        self.wrong_title = False
        self.race = False

    def request(self, method, url, *, body, timeout):
        parts = urlsplit(url)
        route = parts.path.split("/wp-json", 1)[1]
        query = parse_qs(parts.query)
        headers = {}
        if route == "/":
            data = {"url": "https://www.example.test", "home": "https://www.example.test",
                    "namespaces": ["wp/v2"]}
        elif route == "/wp/v2/users/me":
            data = {"id": 2 if self.bad_account else 1, "capabilities": {
                k: True for k in ("edit_pages", "edit_others_pages", "read_private_pages", "upload_files")}}
        elif route in ("/wp/v2/pages", "/wp/v2/media"):
            rows = self.pages if route.endswith("pages") else self.media
            size, page = int(query["per_page"][0]), int(query["page"][0])
            headers = {"X-WP-Total": str(len(rows)), "X-WP-TotalPages": str((len(rows) + size - 1) // size)}
            data = rows[(page - 1) * size:page * size]
            if self.bad_page:
                headers["X-WP-Total"] = "99999"
        elif route == "/camalanca/v1/draft-promotions" and method == "POST":
            self.posts += 1
            if self.race:
                self.pages.append({"id": 31, "slug": body["slug"], "status": "draft",
                                   "title": {"raw": "Concurrent"}, "content": {"raw": "Other"}})
                self.reject = True
            if self.reject:
                self.receipts[body["operation"]] = {"operation": body["operation"],
                                                    "source_id": body["source_id"], "state": "not_applied"}
                return Response(409, {}, {}, url)
            ident = 30
            self.pages.append({"id": ident, "slug": body["slug"], "status": "draft",
                               "parent": body["parent"], "title": {"raw": "Changed" if self.wrong_title else body["title"]},
                               "content": {"raw": body["content"]}, "modified_gmt": "2026-12-21T12:00:00"})
            data = {"id": ident, "operation": body["operation"], "source_id": body["source_id"]}
            self.receipts[body["operation"]] = data
            if self.lost:
                raise TimeoutError()
        elif route.startswith("/camalanca/v1/draft-promotions/"):
            op = route.rsplit("/", 1)[1]
            data = self.receipts.get(op, {})
        elif route.startswith("/wp/v2/pages/"):
            data = next(p for p in self.pages if p["id"] == int(route.rsplit("/", 1)[1]))
        else:
            raise AssertionError(route)
        return Response(200, headers, deepcopy(data), url)


class VerifiedPromotionTest(unittest.TestCase):
    def setUp(self):
        f = test_references.ReferenceTest()
        f.setUp()
        self.f = f
        self.server = FakeProduction()
        self.channel = ProductionChannel(f.production["target"], 1, self.server.request)
        self.manifest = dict(f.manifest, title="Mostra")
        self.approval = dict(f.approval, manifest_sha256=release_manifest(self.manifest)["manifest_sha256"])
        self.bundle = dict(manifest=self.manifest, staging=f.staging, production=f.production,
                           approval=self.approval, content=f.content, links=f.links)
        self.package = freeze_release(self.bundle)
        self.review = {"source_id": "exhibit", "revision": "r1",
                       "manifest_sha256": self.approval["manifest_sha256"],
                       "reviews": {k: {"reviewer": "reviewer", "evidence": "review-1"}
                                   for k in ("texts", "sources", "media_rights", "mobile")},
                       "media_reviews": {"photo": {"sha256": "b" * 64, "reviewer": "reviewer", "evidence": "rights"}},
                       "mobile_checks": [{"width": 375, "overflow": "pass", "navigation": "pass",
                                          "media": "pass", "evidence": "mobile"}]}
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.journal = Path(self.temp.name) / "journal.json"

    def evidence(self):
        return ({"target": self.f.production["target"], "sources": [{"id": 12, "source_id": "visit"}]},
                self.f.production["media"], None)

    def options(self):
        return dict(channel=self.channel, observe_staging=lambda: self.f.staging,
                    observe_evidence=self.evidence, journal=self.journal, verify_contract=lambda *_: True)

    def execute(self, **overrides):
        options = dict(self.options(), pilot_review=self.review, actor="operator", authorize=lambda *_: True)
        options.update(overrides)
        return execute_verified_promotion(self.package, self.package["sha256"], **options)

    def test_create_and_verify(self):
        self.assertEqual(self.execute()["state"], "recovered")
        self.assertEqual(self.server.posts, 1)
        self.assertEqual(self.server.pages[-1]["status"], "draft")

    def test_lost_response_reconciled_without_retry(self):
        import json
        self.server.lost = True
        with self.assertRaises(ClientError):
            self.execute()
        operation = json.loads(self.journal.read_text())["records"][0]["operation"]
        result = reconcile_verified_promotion(self.package, self.package["sha256"], operation, **self.options())
        self.assertEqual(result["state"], "recovered")
        self.assertEqual(self.server.posts, 1)

    def test_gates_block_before_write(self):
        for options in ({"authorize": lambda *_: False}, {"verify_contract": lambda *_: False},
                        {"pilot_review": dict(self.review, mobile_checks=[])}):
            with self.subTest(options=options), self.assertRaises(ClientError):
                self.execute(**options)
        self.server.bad_account = True
        with self.assertRaises(ClientError):
            self.execute()
        self.assertEqual(self.server.posts, 0)
        self.assertFalse(self.journal.exists())

    def test_bad_pagination_and_changed_inventory(self):
        self.server.bad_page = True
        with self.assertRaises(ClientError):
            self.execute()
        self.server.bad_page = False
        self.server.pages[0]["slug"] = "changed"
        with self.assertRaises(ClientError):
            self.execute()
        self.assertEqual(self.server.posts, 0)

    def test_title_and_strict_inventory_id(self):
        draft = {"target": self.f.production["target"], "source_id": "exhibit", "id": 30,
                 "status": "draft", "revision": "r", "title": "Mostra",
                 "content_sha256": self.package["rendered_sha256"]}
        current = deepcopy(self.f.production)
        current["pages"].append({"source_id": "exhibit", "id": 30.0, "slug": "mostra", "status": "draft"})
        with self.assertRaises(ClientError):
            reconcile_promotion(self.manifest, self.f.staging, self.f.production, current,
                                self.approval, self.f.content, self.f.links, draft)

    def test_conflict_reconciled_without_retry(self):
        import json
        self.server.reject = True
        with self.assertRaises(ClientError):
            self.execute()
        operation = json.loads(self.journal.read_text())["records"][0]["operation"]
        result = reconcile_verified_promotion(self.package, self.package["sha256"], operation, **self.options())
        self.assertEqual(result["state"], "not_applied")
        self.assertEqual(self.server.posts, 1)

    def test_changed_title_leaves_uncertain_intent(self):
        import json
        self.server.wrong_title = True
        with self.assertRaises(ClientError):
            self.execute()
        record = json.loads(self.journal.read_text())["records"][0]
        self.assertEqual(record["state"], "ambiguous")
        with self.assertRaises(ClientError):
            reconcile_verified_promotion(self.package, self.package["sha256"], record["operation"], **self.options())
        self.assertEqual(self.server.posts, 1)

    def test_concurrent_slug_conflict_blocks_reconciliation(self):
        import json
        self.server.race = True
        with self.assertRaises(ClientError):
            self.execute()
        operation = json.loads(self.journal.read_text())["records"][0]["operation"]
        with self.assertRaises(ClientError):
            reconcile_verified_promotion(self.package, self.package["sha256"], operation, **self.options())
        self.assertEqual(self.server.posts, 1)
        self.assertEqual(len(self.server.pages), 2)

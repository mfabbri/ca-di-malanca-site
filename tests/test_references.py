from hashlib import sha256
import unittest

from camalanca.client import ClientError
from camalanca.references import _staging_reference, publication_check, rewrite_release
from camalanca.release import release_manifest


class ReferenceTest(unittest.TestCase):
    def test_residual_reference_detects_repeated_encoding(self):
        root = "https://example.test/staging"
        for path in ("/staging/page", "/%2573taging/page", "/other/%252e%252e/staging/page",
                     "/staging%255cpage"):
            with self.subTest(path=path):
                self.assertTrue(_staging_reference("https://example.test" + path, root))
        self.assertFalse(_staging_reference("https://example.test/staging-other/page", root))

    def setUp(self):
        self.content = (
            '<!-- wp:paragraph -->\n<p><a href="https://stage.example.test/visit">Visita</a></p>\n'
            '<!-- /wp:paragraph -->\n\n<!-- wp:image {"id":7} -->\n'
            '<figure class="wp-block-image"><img src="https://stage.example.test/uploads/photo.jpg" '
            'alt="Sala" class="wp-image-7" /></figure>\n<!-- /wp:image -->')
        self.manifest = {
            "source_id": "exhibit", "slug": "mostra", "staging_target": "https://stage.example.test",
            "production_target": "https://www.example.test", "revision": "r1",
            "content_sha256": sha256(self.content.encode()).hexdigest(), "source_commit": "a" * 40,
            "renderer_version": "1", "theme_version": "1", "parent": None, "links": ["visit"],
            "media": [{"source_id": "photo", "sha256": "b" * 64, "staging_id": 7,
                       "alt": "Sala", "caption": "", "rights": "reviewed", "source": "fixture"}]}
        self.staging = {"target": self.manifest["staging_target"], "source_id": "exhibit",
                        "revision": "r1", "content_sha256": self.manifest["content_sha256"]}
        self.production = {"target": self.manifest["production_target"],
                           "pages": [{"source_id": "visit", "id": 12, "slug": "visit", "status": "publish"}],
                           "media": [{"source_id": "photo", "id": 20, "sha256": "b" * 64,
                                      "url": "https://www.example.test/uploads/photo.jpg"}]}
        self.approval = {"manifest_sha256": release_manifest(self.manifest)["manifest_sha256"],
                         "target": self.production["target"], "revision": "r1", "approver": "reviewer"}
        self.links = [{"source_id": "visit", "production_id": 12,
                       "staging_url": "https://stage.example.test/visit",
                       "production_url": "https://www.example.test/visit"}]

    def render(self, content=None, links=None):
        return rewrite_release(self.manifest, self.staging, self.production, self.approval,
                               self.content if content is None else content,
                               self.links if links is None else links)

    def test_rewrites_image_and_link(self):
        result = self.render()
        self.assertIn('<!-- wp:image {"id":20} -->', result["content"])
        self.assertIn('class="wp-image-20"', result["content"])
        self.assertIn('href="https://www.example.test/visit"', result["content"])
        self.assertNotIn("stage.example.test", result["content"])

    def test_only_anchor_href_is_rewritten(self):
        content = self.content + '<p data-href="https://stage.example.test/visit">href="https://stage.example.test/visit"</p>'
        manifest = dict(self.manifest, content_sha256=sha256(content.encode()).hexdigest())
        staging = dict(self.staging, content_sha256=manifest["content_sha256"])
        approval = dict(self.approval, manifest_sha256=release_manifest(manifest)["manifest_sha256"])
        result = rewrite_release(manifest, staging, self.production, approval, content, self.links)
        self.assertIn('<p data-href="https://stage.example.test/visit">href="https://stage.example.test/visit"</p>',
                      result["content"])
        self.assertIn('href="https://www.example.test/visit"', result["content"])

    def test_rejects_drift_missing_and_wrong_identity(self):
        with self.assertRaises(ClientError):
            self.render(content=self.content + "changed")
        for links in ([], [dict(self.links[0], production_id=99)],
                      [dict(self.links[0], production_url="https://evil.example.test/visit")]):
            with self.assertRaises(ClientError):
                self.render(links=links)

    def test_rejects_distinct_identities_with_same_destination_url(self):
        manifest = dict(self.manifest, links=["visit", "other"])
        approval = dict(self.approval, manifest_sha256=release_manifest(manifest)["manifest_sha256"])
        production = dict(self.production, pages=self.production["pages"] + [
            {"source_id": "other", "id": 13, "slug": "other", "status": "publish"}])
        links = self.links + [dict(self.links[0], source_id="other", production_id=13,
                                   staging_url="https://stage.example.test/other")]
        with self.assertRaisesRegex(ClientError, "Mapping URL"):
            rewrite_release(manifest, self.staging, production, approval, self.content, links)

    def test_rejects_residual_staging_query_and_alt_drift(self):
        for content in (self.content + '<a href="https://stage.example.test/private?x=1">x</a>',
                        self.content + "<a href='https://stage.example.test/a%20b'>x</a>",
                        self.content + '<img srcset="https://stage.example.test/a%20b 2x">',
                        self.content.replace('alt="Sala"', 'alt="Changed"')):
            with self.subTest(content=content):
                manifest = dict(self.manifest, content_sha256=sha256(content.encode()).hexdigest())
                staging = dict(self.staging, content_sha256=manifest["content_sha256"])
                approval = dict(self.approval, manifest_sha256=release_manifest(manifest)["manifest_sha256"])
                with self.assertRaises(ClientError):
                    rewrite_release(manifest, staging, self.production, approval, content, self.links)

    def test_publication_requires_separate_revision_bound_approval(self):
        result = self.render()
        draft = {"target": self.production["target"], "source_id": "exhibit", "id": 30,
                 "status": "draft", "revision": "prod-r1", "content_sha256": result["content_sha256"]}
        approval = {k: draft[k] for k in ("target", "source_id", "id", "revision", "content_sha256")}
        approval.update(manifest_sha256=result["manifest_sha256"], approver="reviewer")
        args = (self.manifest, self.staging, self.production, self.approval, self.content, self.links)
        self.assertEqual(publication_check(*args, draft, approval)["action"], "publish_requires_execution_gate")
        for changed in (dict(draft, revision="prod-r2"), dict(draft, status="publish"),
                        dict(draft, id=12), dict(draft, id=20),
                        dict(draft, content_sha256="0" * 64)):
            changed_approval = dict(approval, id=changed["id"])
            with self.assertRaises(ClientError):
                publication_check(*args, changed, changed_approval)


if __name__ == "__main__":
    unittest.main()

import contextlib
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
import unittest

from camalanca.cli import main
from camalanca.client import ClientError
from camalanca.preview import preview_source


class PreviewTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / "preview.json"
        self.source = {
            "source_id": "sample.01",
            "slug": "mostra-di-prova",
            "title": "Mostra d’identità",
            "type": "mostra",
            "summary": "Sommario di prova",
            "markdown": "## Prima sezione\n\nPrima riga\nseconda riga.\n\n### Nota\nUn dettaglio.",
        }

    def write_source(self, **updates):
        self.path.write_text(json.dumps({**self.source, **updates}), encoding="utf-8")

    def run_cli(self, *options):
        output, error = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            status = main(["preview", str(self.path), *options])
        return status, output.getvalue(), error.getvalue()

    def test_preview_cli_serializes_blocks_and_stable_digest(self):
        self.write_source()
        status, stdout, stderr = self.run_cli()
        self.assertEqual((status, stderr), (0, ""))
        result = json.loads(stdout)
        self.assertEqual(result["mode"], "offline")
        rendered = result["data"]
        self.assertEqual(rendered["source_id"], self.source["source_id"])
        self.assertIn('<!-- wp:heading {"level":3} -->\n<h3 class="wp-block-heading">Nota</h3>',
                      rendered["content"])
        self.assertIn("<p>Prima riga seconda riga.</p>", rendered["content"])
        self.assertEqual(rendered["content_sha256"], sha256(rendered["content"].encode()).hexdigest())
        self.write_source(markdown=self.source["markdown"].replace("\n", "\r\n"))
        self.assertEqual(preview_source(self.path), rendered)

    def test_preview_escapes_html_and_block_delimiters(self):
        self.write_source(title="<Scena>", markdown='<!-- /wp:paragraph --> <script>test()</script>')
        status, html, stderr = self.run_cli("--format", "html")
        self.assertEqual((status, stderr), (0, ""))
        self.assertTrue(html.startswith("<!doctype html>"))
        self.assertIn("<h1>&lt;Scena&gt;</h1>", html)
        self.assertIn("&lt;script&gt;test()&lt;/script&gt;", html)
        self.assertNotIn("<script>", html)
        content = preview_source(self.path)["content"]
        self.assertEqual(content.count("<!-- /wp:paragraph -->"), 2)

    def test_preview_rejects_bad_metadata_and_unresolved_references(self):
        for updates in ({"slug": "../demo"}, {"markdown": ""}, {"title": "\ud800"},
                        {"media": ["unresolved"]}):
            with self.subTest(updates=updates):
                self.write_source(**updates)
                status, stdout, error = self.run_cli()
                self.assertEqual((status, stdout), (1, ""))
                self.assertTrue(any(term in error.lower() for term in ("fonte", "media")))

    def test_preview_rejects_duplicate_source_fields(self):
        self.path.write_bytes(b'{"source_id":"first","source_id":"second"}')
        with self.assertRaisesRegex(ClientError, "Fonte editoriale non valida"):
            preview_source(self.path)

    def test_preview_serializes_flat_lists_as_native_gutenberg_and_html(self):
        self.write_source(markdown="Introduzione\n- Prima\n- Seconda\n\n1. Uno\n2. Due\n\nConclusione")
        rendered = preview_source(self.path)
        expected = (
            '<!-- wp:list -->\n<ul class="wp-block-list"><!-- wp:list-item -->\n<li>Prima</li>\n'
            '<!-- /wp:list-item -->\n\n<!-- wp:list-item -->\n<li>Seconda</li>\n'
            '<!-- /wp:list-item --></ul>\n<!-- /wp:list -->'
        )
        self.assertIn(expected, rendered["content"])
        self.assertIn('<!-- wp:list {"ordered":true} -->\n<ol class="wp-block-list">',
                      rendered["content"])
        self.assertIn("<p>Conclusione</p>", rendered["content"])
        self.assertEqual(rendered["content_sha256"], sha256(rendered["content"].encode()).hexdigest())
        html = preview_source(self.path, html=True)
        self.assertIn('<ul class="wp-block-list"><li>Prima</li>\n\n<li>Seconda</li></ul>', html)
        self.assertNotIn("wp:list-item", html)

    def test_preview_activates_only_supported_link_destinations(self):
        self.write_source(markdown=(
            "- [Fonte & merito](https://example.test/a?x=1&y=2)\n"
            "- [Nota](#nota-1)\n"
            "- [script](javascript:alert)\n"
            "- [credenziali](https://user@example.test)\n"
            "- [protocollo](//example.test)\n"
            "- [host ambiguo](https://example.test:99999)"
        ))
        for html in (False, True):
            with self.subTest(html=html):
                result = preview_source(self.path, html=html)
                markup = result if html else result["content"]
                self.assertEqual(markup.count("<a href="), 2)
                self.assertIn('<a href="https://example.test/a?x=1&amp;y=2">Fonte &amp; merito</a>', markup)
                self.assertIn('<a href="#nota-1">Nota</a>', markup)
                self.assertIn("[script](javascript:alert)", markup)

    def test_preview_links_only_verified_reused_media(self):
        from camalanca.client import ClientError
        self.write_source(media=["photo.01"])
        with self.assertRaisesRegex(ClientError, "senza un piano media"):
            preview_source(self.path)
        plan = {"items": [{
            "action": "reuse", "attachment_id": 31,
            "media": {"source_id": "photo.01", "url": "https://example.test/photo.jpg", "alt": "La sala", "mime": "image/jpeg"},
        }]}
        rendered = preview_source(self.path, media_plan=plan)
        self.assertIn('<!-- wp:image {"id":31} -->', rendered["content"])
        self.assertIn('src="https://example.test/photo.jpg"', rendered["content"])
        pdf = {"action": "reuse", "attachment_id": 32, "media": {
            "source_id": "document.01", "url": "https://example.test/doc.pdf?x=1&y=2",
            "alt": "Documento & fonte", "mime": "application/pdf",
        }}
        self.write_source(media=["photo.01", "document.01"])
        combined = preview_source(self.path, media_plan={"items": [*plan["items"], pdf]})["content"]
        self.assertIn('<p><a href="https://example.test/doc.pdf?x=1&amp;y=2">Documento &amp; fonte</a></p>', combined)
        self.assertEqual(combined.count("<!-- wp:image "), 1)
        self.write_source(media=["photo.01"])
        bad = {**plan["items"][0], "media": {**plan["items"][0]["media"], "mime": "video/mp4"}}
        with self.assertRaisesRegex(ClientError, "non risolto"):
            preview_source(self.path, media_plan={"items": [bad]})
        with self.assertRaisesRegex(ClientError, "non risolto"):
            preview_source(self.path, media_plan={"items": [{**plan["items"][0], "action": "create"}]})
        with self.assertRaisesRegex(ClientError, "duplicato"):
            preview_source(self.path, media_plan={"items": plan["items"] * 2})
        for url in ("https://example.test/a b", "https://example.test:0/a", "https://example.test/a\\b"):
            item = {**plan["items"][0], "media": {**plan["items"][0]["media"], "url": url}}
            with self.subTest(url=url), self.assertRaisesRegex(ClientError, "non risolto"):
                preview_source(self.path, media_plan={"items": [item]})


if __name__ == "__main__":
    unittest.main()

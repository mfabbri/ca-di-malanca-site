import runpy
import unittest

replace_photo = runpy.run_path("scripts/drivehub-page-edit.py")["replace_photo"]
deduplicate_photo = runpy.run_path("scripts/drivehub-page-edit.py")["deduplicate_photo"]


class PhotoEditTest(unittest.TestCase):
    def test_only_legacy_image_replaced(self):
        image = '<img src="https://drive.google.com/uc?id=sample" alt="Photo">'
        raw = ('<!-- wp:html --><section><figure>' + image + '</figure>'
               '<a href="https://example.test/">Link</a>'
               '[drivehub id="42"]</section><!-- /wp:html -->')
        self.assertEqual(replace_photo(raw, 42), raw.replace(image, '[drivehub id="42"]'))

    def test_rejects_ambiguous_or_unmapped(self):
        raw = '<!-- wp:html --><img src="https://drive.google.com/uc?id=x">[drivehub id="42"]'
        with self.assertRaises(ValueError):
            replace_photo(raw, 43)
        with self.assertRaises(ValueError):
            replace_photo(raw + '<img src="https://drive.google.com/uc?id=y">', 42)

    def test_rejects_link_parent(self):
        raw = '<!-- wp:html --><a><img src="https://drive.google.com/uc?id=x"></a>[drivehub id="42"]'
        with self.assertRaises(ValueError):
            replace_photo(raw, 42)

    def test_deduplicates_and_preserves_link(self):
        raw = ('<!-- wp:html --><figure>[drivehub id="42"]</figure><!-- /wp:html -->'
               '<!-- wp:shortcode -->[drivehub id="42"]<!-- /wp:shortcode -->')
        result = deduplicate_photo(raw, 42)
        self.assertEqual(result.count('[drivehub id="42"]'), 1)
        self.assertIn('href="#cdm-drivehub-foto-collaudo"', result)
        self.assertIn('id="cdm-drivehub-foto-collaudo"', result)

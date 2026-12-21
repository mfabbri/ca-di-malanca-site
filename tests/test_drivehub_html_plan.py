import unittest

from camalanca.drivehub_html_plan import html_placement_plan
from camalanca.drivehub_replacement import digest


class HtmlPlanTests(unittest.TestCase):
    def setUp(self):
        self.img = '<img src="photo.jpg" alt="Photo">'
        self.block = ('<!-- wp:image {"id":1} --><figure class="image">' + self.img +
                      '<figcaption class="caption">A &amp; B</figcaption></figure><!-- /wp:image -->')
        self.raw = '<header><a><img src="logo.svg"></a></header>' + self.block
        self.item = {"original": self.img, "src": "photo.jpg", "action": "replace"}

    def test_pending_never_returns_candidate(self):
        plan = html_placement_plan(self.raw, digest(self.raw), [self.item])
        self.assertEqual(plan["pending"], 1)
        self.assertIsNone(plan["content"])

    def test_preserves_caption_and_logo(self):
        plan = html_placement_plan(self.raw, digest(self.raw), [dict(self.item, module_id=8)])
        self.assertIn('[drivehub id="8"]', plan["content"])
        self.assertIn('<p>A &amp; B</p>', plan["content"])
        self.assertIn('<a><img src="logo.svg"></a>', plan["content"])
        self.assertNotIn('wp:image', plan["content"])

    def test_rejects_drift_ambiguity_and_linked_images(self):
        for raw, revision, items in [
            (self.raw, "bad", [self.item]),
            (self.raw + self.img, digest(self.raw + self.img), [self.item]),
            (self.raw, digest(self.raw), [self.item, self.item]),
            (self.raw, digest(self.raw), [dict(self.item, src="other")]),
            (self.raw, digest(self.raw), [dict(self.item, module_id=True)]),
        ]:
            with self.assertRaises(ValueError):
                html_placement_plan(raw, revision, items)
        linked = '<a>' + self.block + '</a>'
        with self.assertRaises(ValueError):
            html_placement_plan(linked, digest(linked), [self.item])

    def test_retains_header_image(self):
        item = {"original": '<img src="logo.svg">', "src": "logo.svg", "action": "retain"}
        plan = html_placement_plan(self.raw, digest(self.raw), [item])
        self.assertEqual(plan["content"], self.raw)

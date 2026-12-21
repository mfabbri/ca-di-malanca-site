import unittest

from camalanca.drivehub_batch import check_revision_baseline, replacement_batch
from camalanca.drivehub_replacement import digest


class BatchTests(unittest.TestCase):
    def test_baseline_requires_complete_matching_revisions(self):
        baseline = {"home": "a" * 64, "association": "b" * 64}
        check_revision_baseline(baseline.copy(), baseline)
        for proposed in ({"home": "a" * 64}, dict(baseline, home="c" * 64), {}):
            with self.assertRaises(ValueError):
                check_revision_baseline(proposed, baseline)

    def setUp(self):
        self.images = [{"source_id": "photo", "sha256": "a" * 64,
                        "module_id": 7, "src": "photo.jpg"}]
        self.block = '<!-- wp:image --><figure><img src="photo.jpg"/></figure><!-- /wp:image -->'
        raw = "<p>Text</p>" + self.block
        self.pages = [{"page_id": n, "revision_sha256": digest(raw), "raw": raw,
                       "status": "private", "placements": [{"source_id": "photo", "block": self.block}]}
                      for n in (2, 1)]

    def test_batch_is_sorted_and_reuses_module(self):
        result = replacement_batch(self.images, self.pages)
        self.assertEqual([p["page_id"] for p in result["pages"]], [1, 2])
        self.assertTrue(all('[drivehub id="7"]' in p["content"] for p in result["pages"]))
        self.assertIn(self.block, self.pages[0]["raw"])

    def test_rejects_mismatched_source(self):
        self.images[0]["src"] = "other.jpg"
        with self.assertRaises(ValueError):
            replacement_batch(self.images, self.pages)

    def test_rejects_drift_anywhere(self):
        self.pages[1]["raw"] += "changed"
        with self.assertRaises(ValueError):
            replacement_batch(self.images, self.pages)

    def test_rejects_missing_module_and_duplicate_page(self):
        self.images[0]["module_id"] = None
        with self.assertRaises(ValueError):
            replacement_batch(self.images, self.pages)
        self.images[0]["module_id"] = 7
        self.pages[1]["page_id"] = 2
        with self.assertRaises(ValueError):
            replacement_batch(self.images, self.pages)

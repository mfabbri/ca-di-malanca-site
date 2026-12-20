import unittest

from camalanca.drivehub_replacement import digest, replacement_plan
from camalanca.drivehub_storage import storage_comparison


class ReplacementTests(unittest.TestCase):
    def setUp(self):
        self.block = '<!-- wp:image {"id":1} --><figure><img src="photo.jpg" alt="Photo"/></figure><!-- /wp:image -->'
        self.raw = '<header><img src="logo.png"></header>' + self.block + '<p>Text</p>'
        self.placement = {"block": self.block, "module_id": 7}

    def test_scoped_replacement(self):
        plan = replacement_plan(self.raw, digest(self.raw), "private", [self.placement])
        self.assertIn('<header><img src="logo.png"></header>', plan["content"])
        self.assertIn('<!-- wp:shortcode -->[drivehub id="7"]<!-- /wp:shortcode -->', plan["content"])
        self.assertEqual(plan["after_sha256"], digest(plan["content"]))

    def test_rejects_drift_status_duplicates_and_caption(self):
        for revision, status, placements in [
            ("wrong", "private", [self.placement]),
            (digest(self.raw), "publish", [self.placement]),
            (digest(self.raw), "private", [self.placement, self.placement]),
            (digest(self.raw), "private", [dict(self.placement, module_id=True)]),
        ]:
            with self.assertRaises(ValueError):
                replacement_plan(self.raw, revision, status, placements)
        caption = self.block.replace("</figure>", "<figcaption>Caption</figcaption></figure>")
        with self.assertRaises(ValueError):
            replacement_plan(caption, digest(caption), "private", [{"block": caption, "module_id": 7}])


class StorageTests(unittest.TestCase):
    def test_net_includes_cache_and_new_files(self):
        result = storage_comparison({"media/a": 100}, {"cache/a": 30, "media/b": 10},
                                    complete_before=True, complete_after=True)
        self.assertEqual(result["net_saved_bytes"], 60)
        self.assertEqual(result["added_files"], 2)

    def test_partial_and_growth(self):
        self.assertIsNone(storage_comparison({}, {"cache/a": 10})["net_saved_bytes"])
        self.assertEqual(storage_comparison({}, {"cache/a": 10}, complete_before=True,
                                            complete_after=True)["net_saved_bytes"], -10)

    def test_invalid_inventory(self):
        for inventory in [{"../a": 1}, {"a": -1}, {"a": True}, {"a//b": 1}]:
            with self.assertRaises(ValueError):
                storage_comparison(inventory, {})

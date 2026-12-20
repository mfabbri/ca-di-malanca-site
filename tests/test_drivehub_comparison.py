import unittest

from camalanca.drivehub_comparison import comparison_plan


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.images = [{"source_id": "first", "sha256": "a" * 64, "module_id": 7},
                       {"source_id": "second", "sha256": "b" * 64}]
        self.pages = [{"page_id": 3, "revision_sha256": "c" * 64, "images": ["first", "second"]},
                      {"page_id": 4, "revision_sha256": "d" * 64, "images": ["second"]}]

    def test_reuse_and_shared_image(self):
        plan = comparison_plan(self.images, self.pages)
        self.assertEqual(plan["state"], "offline_only")
        self.assertEqual([i["action"] for i in plan["images"]], ["reuse", "create_private_module"])
        self.assertTrue(all(p["action"] == "create_private_copy" for p in plan["pages"]))

    def test_digest_stable_and_revision_bound(self):
        original = comparison_plan(self.images, self.pages)["plan_sha256"]
        self.assertEqual(original, comparison_plan(self.images[::-1], self.pages[::-1])["plan_sha256"])
        self.pages[0]["revision_sha256"] = "e" * 64
        self.assertNotEqual(original, comparison_plan(self.images, self.pages)["plan_sha256"])

    def test_duplicate_digest_or_module(self):
        for field, value in [("sha256", "a" * 64), ("module_id", 7), ("source_id", "first")]:
            with self.subTest(field=field):
                images = [self.images[0], dict(self.images[1], **{field: value})]
                with self.assertRaises(ValueError):
                    comparison_plan(images, self.pages)

    def test_invalid_page_mapping(self):
        for changes in [{"images": ["missing"]}, {"images": ["first", "first"]},
                        {"revision_sha256": ""}, {"page_id": True}, {"page_id": 4}]:
            with self.subTest(changes=changes):
                with self.assertRaises(ValueError):
                    comparison_plan(self.images, [dict(self.pages[0], **changes), self.pages[1]])

    def test_unused_image_rejected(self):
        with self.assertRaises(ValueError):
            comparison_plan(self.images, [dict(self.pages[0], images=["first"])])


if __name__ == "__main__":
    unittest.main()

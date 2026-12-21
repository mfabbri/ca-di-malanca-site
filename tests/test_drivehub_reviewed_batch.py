import unittest

from camalanca.drivehub_reviewed_batch import reviewed_batch
from camalanca.drivehub_replacement import digest


class ReviewedBatchTests(unittest.TestCase):
    def setUp(self):
        image = '<img src="photo.jpg">'
        raw = '<!-- wp:image --><figure>' + image + '</figure><!-- /wp:image -->'
        self.pages = {"home": {"id": 1, "status": "private", "content": {"raw": raw}}}
        self.approvals = {"home": {"id": 1, "sha256": digest(raw)}}
        self.placements = {"home": [{"original": image, "src": "photo.jpg",
                                     "sha256": "a" * 64, "action": "replace"}]}
        self.media = {"a" * 64: {"src": "photo.jpg", "module_id": 7}}

    def plan(self):
        return reviewed_batch(self.pages, self.approvals, self.placements, self.media)

    def test_candidate_is_private_and_never_authorized(self):
        result = self.plan()
        self.assertFalse(result["write_authorized"])
        self.assertIn('[drivehub id="7"]', result["pages"]["home"]["content"])
        self.assertIn("<img", self.pages["home"]["content"]["raw"])

    def test_rejects_drift_and_wrong_identity(self):
        self.approvals["home"]["sha256"] = "b" * 64
        with self.assertRaises(ValueError):
            self.plan()
        self.approvals["home"]["sha256"] = digest(self.pages["home"]["content"]["raw"])
        self.approvals["home"]["id"] = 2
        with self.assertRaises(ValueError):
            self.plan()

    def test_rejects_incomplete_scope_and_mapping(self):
        self.approvals["other"] = self.approvals["home"]
        with self.assertRaises(ValueError):
            self.plan()
        del self.approvals["other"]
        self.media["a" * 64]["src"] = "other.jpg"
        with self.assertRaises(ValueError):
            self.plan()
        self.media["a" * 64]["src"] = "photo.jpg"
        self.media["a" * 64]["module_id"] = True
        with self.assertRaises(ValueError):
            self.plan()

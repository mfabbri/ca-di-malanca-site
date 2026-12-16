import unittest

from camalanca.client import ClientError
from camalanca.media_metadata import attachment_snapshot, media_description


class AttachmentSnapshotTest(unittest.TestCase):
    def setUp(self):
        self.media = dict(source_id="photo-01", sha256="a" * 64, mime="image/png",
                          alt="Landscape", caption="Caption", rights="Approved",
                          source="private-reference")
        self.record = dict(id=17, description={"raw": media_description(self.media)},
                           caption={"raw": "Caption"}, alt_text="Landscape",
                           mime_type="image/png", source_url="https://stage.example.test/p.png")
        self.origin = "https://stage.example.test"

    def snapshot(self, records, expected=None):
        return attachment_snapshot(records, expected or [self.media], origin=self.origin)

    def test_roundtrip_and_private_source_not_exposed(self):
        self.assertNotIn(self.media["source"], self.record["description"]["raw"])
        self.assertEqual(self.snapshot([self.record])["media"],
                         [dict(self.media, id=17, url=self.record["source_url"])])

    def test_unrelated_records_ignored(self):
        self.assertEqual(self.snapshot([{"description": {"raw": "Unrelated"}}]), {"media": []})

    def test_metadata_drift_and_duplicate_rejected(self):
        for changed in ({"alt_text": "changed"}, {"caption": {"raw": "changed"}},
                        {"mime_type": "image/jpeg"}, {"source_url": "https://other.example.test/p.png"},
                        {"description": {"raw": "CDM1-invalid"}}):
            with self.subTest(changed=changed), self.assertRaises(ClientError):
                self.snapshot([dict(self.record, **changed)])
        with self.assertRaises(ClientError):
            self.snapshot([self.record, self.record])
        with self.assertRaises(ClientError):
            self.snapshot([self.record], [dict(self.media, sha256="b" * 64)])

    def test_missing_raw_and_invalid_origin_rejected(self):
        with self.assertRaises(ClientError):
            self.snapshot([{"description": {"rendered": "text"}}])
        with self.assertRaises(ClientError):
            attachment_snapshot([], [self.media], origin="http://stage.example.test")


if __name__ == "__main__":
    unittest.main()

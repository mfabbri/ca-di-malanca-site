import contextlib
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from camalanca.cli import main
from camalanca.client import ClientError
from camalanca.media import check_media


class MediaCheckTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.manifest = self.root / "media.json"
        self.pdf = b"%PDF-1.7\nSynthetic test document"
        (self.root / "one.pdf").write_bytes(self.pdf)
        self.entry = {
            "source_id": "doc-1", "file": "one.pdf", "alt": "", "caption": "",
            "rights": "Example review record", "source": "Example source record",
        }

    def describe(self, *entries):
        self.manifest.write_text(json.dumps({"media": entries}), encoding="utf-8")

    def test_cli_reports_types_hashes_and_duplicate_bytes(self):
        photo = self.root / "photo.JPG"
        photo.write_bytes(b"\xff\xd8\xffmock")
        (self.root / "copy.pdf").write_bytes(self.pdf)
        self.describe(self.entry, {**self.entry, "source_id": "photo", "file": photo.name, "alt": "Foto"},
                      {**self.entry, "source_id": "doc-2", "file": "copy.pdf"})
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(main(["media", "check", str(self.manifest)]), 0)
        result = json.loads(output.getvalue())
        self.assertEqual(result["mode"], "offline")
        self.assertEqual(result["data"][0], {
            "source_id": "doc-1", "mime": "application/pdf", "bytes": len(self.pdf),
            "sha256": sha256(self.pdf).hexdigest(), "duplicate_of": None,
        })
        self.assertEqual(result["data"][1]["mime"], "image/jpeg")
        self.assertEqual(result["data"][2]["duplicate_of"], "doc-1")
        self.assertNotIn("Example review record", output.getvalue())

    def test_rejects_bad_metadata_and_duplicate_source_ids(self):
        (self.root / "photo.jpg").write_bytes(b"\xff\xd8\xffmock")
        for entries, error in (
            ([{**self.entry, "rights": " "}], "rights obbligatorio"),
            ([{**self.entry, "file": "photo.jpg"}], "Alt obbligatorio"),
            ([self.entry, self.entry], "source_id duplicato"),
        ):
            with self.subTest(error=error):
                self.describe(*entries)
                with self.assertRaisesRegex(ClientError, error):
                    check_media(self.manifest)

    def test_refuses_unsafe_paths_and_filename_signature_mismatch(self):
        (self.root / "mismatch.jpg").write_bytes(self.pdf)
        for name, error in (
            ("../one.pdf", "Percorso relativo"),
            ("D:/one.pdf", "Percorso relativo"),
            ("CON.pdf", "Percorso relativo"),
            ("mismatch.jpg", "Firma"),
        ):
            with self.subTest(name=name):
                self.describe({**self.entry, "file": name, "alt": "Foto"})
                with self.assertRaisesRegex(ClientError, error):
                    check_media(self.manifest)

    def test_refuses_file_or_batch_over_limits(self):
        self.describe(self.entry)
        with patch("camalanca.media._MAX_FILE", len(self.pdf) - 1):
            with self.assertRaisesRegex(ClientError, "20 MiB"):
                check_media(self.manifest)
        self.describe(self.entry, {**self.entry, "source_id": "doc-2"})
        with patch("camalanca.media._MAX_BATCH", len(self.pdf) * 2 - 1):
            with self.assertRaisesRegex(ClientError, "100 MiB"):
                check_media(self.manifest)

    def test_cli_error_omits_local_path_and_has_no_partial_report(self):
        self.describe(self.entry, {**self.entry, "source_id": "missing", "file": "private-file.pdf"})
        output, error = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            self.assertEqual(main(["media", "check", str(self.manifest)]), 1)
        self.assertEqual(output.getvalue(), "")
        self.assertIn("Media 2", error.getvalue())
        self.assertNotIn("private-file.pdf", error.getvalue())

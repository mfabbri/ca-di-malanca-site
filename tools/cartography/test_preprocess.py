from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np

from preprocess import canny_edges, enhance_readability, feature_match, perspective_candidate, process_record, quadrilateral_candidates, sha256_file
from preprocess import ImageRecord


class PreprocessTests(unittest.TestCase):
    def test_readability_preview_keeps_dimensions_and_does_not_mutate_source(self) -> None:
        source = np.zeros((360, 480, 3), dtype=np.uint8)
        cv2.putText(source, "MAP PANEL", (50, 180), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (190, 190, 190), 3)
        before = source.copy()
        enhanced = enhance_readability(source)
        self.assertEqual(enhanced.shape, source.shape)
        np.testing.assert_array_equal(source, before)
        self.assertGreater(int(np.abs(enhanced.astype(np.int16) - source.astype(np.int16)).sum()), 0)

    def test_edges_and_quadrilateral_candidates_are_diagnostics(self) -> None:
        source = np.full((500, 700, 3), 245, dtype=np.uint8)
        cv2.rectangle(source, (80, 60), (620, 430), (20, 20, 20), 8)
        edges = canny_edges(source)
        candidates = quadrilateral_candidates(edges, 1.0)
        self.assertEqual(edges.shape, source.shape[:2])
        self.assertTrue(candidates)
        self.assertIn("sourcePixelCorners", candidates[0])

    def test_identical_image_feature_match_is_pixel_diagnostic_only(self) -> None:
        rng = np.random.default_rng(42)
        image = rng.integers(0, 256, (600, 800, 3), dtype=np.uint8)
        result = feature_match(image, image.copy())
        self.assertGreaterEqual(result["inliers"], 8)
        self.assertEqual(result["status"], "candidate_only_requires_human_review")
        self.assertIsNotNone(result["reprojectionRmsPixels"])

    def test_perspective_candidate_returns_new_image_without_mutating_sources(self) -> None:
        source = np.zeros((120, 160, 3), dtype=np.uint8)
        source[20:100, 25:140] = (40, 100, 180)
        target = np.full((150, 200, 3), 15, dtype=np.uint8)
        before = source.copy()
        matrix = [[1.1, 0, 0], [0, 1.1, 0], [0, 0, 1]]
        warped = perspective_candidate(source, target, matrix)
        self.assertEqual(warped.shape, target.shape)
        np.testing.assert_array_equal(source, before)

    def test_card_outputs_mark_spatial_and_historical_approval_absent(self) -> None:
        image = np.full((320, 480, 3), 230, dtype=np.uint8)
        cv2.putText(image, "M06 PILOT", (45, 170), cv2.FONT_HERSHEY_SIMPLEX, 1, (20, 20, 20), 3)
        record = ImageRecord("M06", "private-M06.jpeg", "image", image, image.shape[1], image.shape[0])
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            result = process_record(record, output, max_side=480)
            self.assertEqual(result["spatialRegistration"], {"status": "not_performed", "approved": False})
            self.assertFalse(result["historicalReview"]["approved"])
            self.assertTrue(all((output / item["path"]).is_file() for item in result["outputs"]))
            self.assertTrue(all(len(item["sha256"]) == 64 for item in result["outputs"]))
            self.assertTrue((output / result["outputs"][0]["path"]).is_file())
            self.assertEqual(len(sha256_file(output / result["outputs"][0]["path"])), 64)


if __name__ == "__main__":
    unittest.main()

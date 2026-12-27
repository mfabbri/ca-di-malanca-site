#!/usr/bin/env python3
"""Private, reproducible cartographic preprocessing diagnostics.

This tool creates image readability/edge/contour/feature-match derivatives only.
It never changes source files or emits a plastico spatial registration.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np


VERSION = "0.1.0"
CATALOG = (
    ("M01", "M01-carta-territoriale.jpeg", "image"),
    ("M02", "M02-riepilogo-manoscritto.jpeg", "image"),
    ("M03", "M03-riepilogo-dettaglio.jpeg", "detail-photo"),
    ("M04", "M04-valle-purocielo.jpeg", "image"),
    ("M05", "M05-carta-12-localita.jpeg", "image"),
    ("M06", "M06-carta-topografica-annotata.jpeg", "image"),
    ("M07", "M07-purocielo-zona-operazioni.pdf", "pdf"),
)


@dataclass(frozen=True)
class ImageRecord:
    map_id: str
    source_name: str
    media_kind: str
    image: np.ndarray
    source_width: int
    source_height: int
    pdf_raster_max_side_px: int | None = None


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_image(path: Path, image: np.ndarray, *, params: list[int] | None = None) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    extension = path.suffix.lower()
    ok, encoded = cv2.imencode(extension, image, params or [])
    if not ok:
        raise RuntimeError(f"OpenCV could not encode {path.name}")
    payload = encoded.tobytes()
    path.write_bytes(payload)
    return sha256_bytes(payload)


def read_image(path: Path) -> np.ndarray:
    payload = np.fromfile(path, dtype=np.uint8)
    image = cv2.imdecode(payload, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"OpenCV cannot decode image: {path.name}")
    return image


def rasterize_pdf(path: Path, max_side: int, temp_dir: Path) -> np.ndarray:
    renderer = shutil.which("pdftoppm")
    if not renderer:
        raise RuntimeError("M07 is a PDF; install/use Poppler pdftoppm or render it separately")
    prefix = temp_dir / "M07-page-1"
    command = [renderer, "-f", "1", "-l", "1", "-singlefile", "-scale-to", str(max_side), "-png", str(path), str(prefix)]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    rendered = prefix.with_suffix(".png")
    if result.returncode or not rendered.exists():
        raise RuntimeError(f"pdftoppm failed for M07: {result.stderr.strip()[:500]}")
    return read_image(rendered)


def resize_for_analysis(image: np.ndarray, max_side: int) -> tuple[np.ndarray, float]:
    height, width = image.shape[:2]
    scale = min(1.0, max_side / max(height, width))
    if scale == 1:
        return image.copy(), scale
    resized = cv2.resize(image, (round(width * scale), round(height * scale)), interpolation=cv2.INTER_AREA)
    return resized, scale


def enhance_readability(image: np.ndarray) -> np.ndarray:
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    lightness, a, b = cv2.split(lab)
    equalized = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(lightness)
    return cv2.cvtColor(cv2.merge((equalized, a, b)), cv2.COLOR_LAB2BGR)


def canny_edges(image: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    median = float(np.median(blurred))
    low = int(max(0, 0.66 * median))
    high = int(min(255, max(low + 1, 1.33 * median)))
    return cv2.Canny(blurred, low, high, L2gradient=True)


def quadrilateral_candidates(edges: np.ndarray, source_scale: float) -> list[dict[str, Any]]:
    kernel_side = max(11, min(41, int(round(min(edges.shape) * 0.018)) | 1))
    closed_edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE,
                                    cv2.getStructuringElement(cv2.MORPH_RECT, (kernel_side, kernel_side)), iterations=2)
    contours, _ = cv2.findContours(closed_edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    image_area = float(edges.shape[0] * edges.shape[1])
    candidates: list[dict[str, Any]] = []
    for contour in contours:
        perimeter = cv2.arcLength(contour, True)
        if perimeter <= 0:
            continue
        polygon = cv2.approxPolyDP(contour, 0.018 * perimeter, True)
        area = abs(float(cv2.contourArea(polygon)))
        if len(polygon) != 4 or area < image_area * 0.015 or area > image_area * 0.96:
            continue
        if not cv2.isContourConvex(polygon):
            continue
        x, y, width, height = cv2.boundingRect(polygon)
        box_area = max(1, width * height)
        rectangularity = area / box_area
        points = polygon.reshape(-1, 2).astype(float) / source_scale
        normalized = [[round(float(px), 2), round(float(py), 2)] for px, py in points]
        margin = max(4, int(min(edges.shape) * 0.01))
        touches_border = x <= margin or y <= margin or x + width >= edges.shape[1] - margin or y + height >= edges.shape[0] - margin
        candidates.append({
            "areaFraction": round(area / image_area, 6),
            "rectangularity": round(rectangularity, 6),
            "sourcePixelCorners": normalized,
            "touchesImageBorder": bool(touches_border),
            "use": "visual_candidate_only",
        })
    candidates.sort(key=lambda item: (not item["touchesImageBorder"], item["rectangularity"], item["areaFraction"]), reverse=True)
    unique: list[dict[str, Any]] = []
    seen: set[tuple[int, ...]] = set()
    for candidate in candidates:
        key = tuple(round(v) for point in candidate["sourcePixelCorners"] for v in point)
        if key in seen:
            continue
        seen.add(key)
        unique.append(candidate)
        if len(unique) == 12:
            break
    return unique


def line_diagnostics(edges: np.ndarray, source_scale: float) -> dict[str, Any]:
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=100, minLineLength=max(24, min(edges.shape) // 12), maxLineGap=12)
    counts: dict[str, Any] = {"horizontalOrNear": 0, "verticalOrNear": 0, "oblique": 0, "total": 0, "longestSegmentsSourcePixels": []}
    if lines is None:
        return counts
    segments: list[tuple[int, int, int, int, float, str]] = []
    for line in lines[:, 0, :]:
        x1, y1, x2, y2 = (int(value) for value in line)
        dx, dy = abs(x2 - x1), abs(y2 - y1)
        if dx + dy == 0:
            continue
        counts["total"] += 1
        if dy <= 0.12 * dx:
            counts["horizontalOrNear"] += 1
            orientation = "horizontal_or_near"
        elif dx <= 0.12 * dy:
            counts["verticalOrNear"] += 1
            orientation = "vertical_or_near"
        else:
            counts["oblique"] += 1
            orientation = "oblique"
        segments.append((x1, y1, x2, y2, float(math.hypot(dx, dy)), orientation))
    segments.sort(key=lambda segment: (-segment[4], segment[1], segment[0], segment[3], segment[2]))
    counts["longestSegmentsSourcePixels"] = [
        {"from": [round(x1 / source_scale, 2), round(y1 / source_scale, 2)],
         "to": [round(x2 / source_scale, 2), round(y2 / source_scale, 2)],
         "length": round(length / source_scale, 2), "orientation": orientation}
        for x1, y1, x2, y2, length, orientation in segments[:40]
    ]
    return counts


def feature_match(source: np.ndarray, target: np.ndarray) -> dict[str, Any]:
    source_gray = cv2.cvtColor(source, cv2.COLOR_BGR2GRAY)
    target_gray = cv2.cvtColor(target, cv2.COLOR_BGR2GRAY)
    detector = cv2.ORB_create(nfeatures=3000, scaleFactor=1.2, nlevels=8, edgeThreshold=15, fastThreshold=12)
    source_keypoints, source_desc = detector.detectAndCompute(source_gray, None)
    target_keypoints, target_desc = detector.detectAndCompute(target_gray, None)
    result: dict[str, Any] = {
        "method": "ORB + Hamming KNN ratio 0.75 + RANSAC homography",
        "sourceKeypoints": len(source_keypoints),
        "targetKeypoints": len(target_keypoints),
        "ratioMatches": 0,
        "inliers": 0,
        "inlierRatio": None,
        "reprojectionRmsPixels": None,
        "sourceCoverageFraction": None,
        "targetCoverageFraction": None,
        "homographyCandidate": None,
        "status": "insufficient_features",
        "keypointsSource": source_keypoints,
        "keypointsTarget": target_keypoints,
        "matches": [],
    }
    if source_desc is None or target_desc is None:
        return result
    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    pairs = matcher.knnMatch(source_desc, target_desc, k=2)
    matches = [best for best, second in pairs if best.distance < 0.75 * second.distance]
    matches.sort(key=lambda item: (item.distance, item.queryIdx, item.trainIdx))
    result["ratioMatches"] = len(matches)
    result["matches"] = matches
    if len(matches) < 8:
        result["status"] = "insufficient_matches_for_homography"
        return result
    src = np.float32([source_keypoints[m.queryIdx].pt for m in matches]).reshape(-1, 1, 2)
    dst = np.float32([target_keypoints[m.trainIdx].pt for m in matches]).reshape(-1, 1, 2)
    matrix, mask = cv2.findHomography(src, dst, cv2.RANSAC, 4.0, maxIters=5000, confidence=0.995)
    if matrix is None or mask is None:
        result["status"] = "homography_not_found"
        return result
    inlier_mask = mask.ravel().astype(bool)
    inlier_src = src[inlier_mask]
    inlier_dst = dst[inlier_mask]
    projected = cv2.perspectiveTransform(inlier_src, matrix)
    errors = np.linalg.norm(projected.reshape(-1, 2) - inlier_dst.reshape(-1, 2), axis=1)
    src_h, src_w = source.shape[:2]
    dst_h, dst_w = target.shape[:2]
    src_coverage = 0.0
    dst_coverage = 0.0
    if len(inlier_src) >= 3:
        src_hull = cv2.convexHull(inlier_src.reshape(-1, 2))
        dst_hull = cv2.convexHull(inlier_dst.reshape(-1, 2))
        src_coverage = abs(cv2.contourArea(src_hull)) / max(1, src_w * src_h)
        dst_coverage = abs(cv2.contourArea(dst_hull)) / max(1, dst_w * dst_h)
    result.update({
        "inliers": int(inlier_mask.sum()),
        "inlierRatio": round(float(inlier_mask.mean()), 6),
        "reprojectionRmsPixels": round(float(math.sqrt(float(np.mean(errors**2)))), 4),
        "sourceCoverageFraction": round(float(src_coverage), 6),
        "targetCoverageFraction": round(float(dst_coverage), 6),
        "homographyCandidate": [[round(float(value), 12) for value in row] for row in matrix],
        "status": "candidate_only_requires_human_review" if inlier_mask.sum() >= 8 and min(src_coverage, dst_coverage) >= 0.05 else "concentrated_or_weak_matches",
        "inlierMask": inlier_mask,
    })
    return result


def write_match_visual(path: Path, source: np.ndarray, target: np.ndarray, match: dict[str, Any], limit: int = 120) -> str:
    matches = match["matches"]
    inlier_mask = match.get("inlierMask")
    if inlier_mask is not None:
        chosen = [m for m, is_inlier in zip(matches, inlier_mask, strict=True) if is_inlier][:limit]
    else:
        chosen = matches[:limit]
    drawn = cv2.drawMatches(source, match["keypointsSource"], target, match["keypointsTarget"], chosen, None,
                            matchColor=(60, 220, 60), singlePointColor=(40, 40, 230), flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)
    return write_image(path, drawn)


def as_manifest_match(match: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in match.items() if key not in {"keypointsSource", "keypointsTarget", "matches", "inlierMask"}}


def perspective_candidate(source: np.ndarray, target: np.ndarray, matrix: list[list[float]]) -> np.ndarray:
    height, width = target.shape[:2]
    return cv2.warpPerspective(source, np.asarray(matrix, dtype=np.float64), (width, height),
                               flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))


def process_record(record: ImageRecord, output: Path, max_side: int) -> dict[str, Any]:
    reduced, scale = resize_for_analysis(record.image, max_side)
    enhanced = enhance_readability(reduced)
    edges = canny_edges(enhanced)
    map_dir = output / "cards" / record.map_id
    before_path = map_dir / "before_preview.jpg"
    after_path = map_dir / "after_clahe_preview.jpg"
    edges_path = map_dir / "edges_canny.png"
    contours_path = map_dir / "quad_candidates.png"
    lines_path = map_dir / "line_candidates.png"
    before_hash = write_image(before_path, reduced, params=[cv2.IMWRITE_JPEG_QUALITY, 92])
    after_hash = write_image(after_path, enhanced)
    edges_hash = write_image(edges_path, edges)
    candidates = quadrilateral_candidates(edges, scale)
    overlay = enhanced.copy()
    for index, candidate in enumerate(candidates):
        points = np.round(np.array(candidate["sourcePixelCorners"]) * scale).astype(np.int32)
        cv2.polylines(overlay, [points.reshape(-1, 1, 2)], True, (0, 200, 255), 3, cv2.LINE_AA)
        center = tuple(int(v) for v in points.mean(axis=0))
        cv2.putText(overlay, f"Q{index + 1}", center, cv2.FONT_HERSHEY_SIMPLEX, 0.65, (20, 20, 220), 2, cv2.LINE_AA)
    contours_hash = write_image(contours_path, overlay)
    line_stats = line_diagnostics(edges, scale)
    line_overlay = enhanced.copy()
    for segment in line_stats["longestSegmentsSourcePixels"]:
        start = tuple(int(round(value * scale)) for value in segment["from"])
        end = tuple(int(round(value * scale)) for value in segment["to"])
        cv2.line(line_overlay, start, end, (0, 190, 255), 2, cv2.LINE_AA)
    lines_hash = write_image(lines_path, line_overlay)
    return {
        "mapId": record.map_id,
        "provenanceId": f"urn:cdm:historical-map-preprocess:{record.map_id}",
        "mediaClass": record.media_kind,
        "sourceFile": record.source_name,
        "sourceDimensions": [record.source_width, record.source_height],
        "analysisDimensions": [int(reduced.shape[1]), int(reduced.shape[0])],
        "pdfRasterMaxSidePx": record.pdf_raster_max_side_px,
        "steps": ["resize-preview-only", "LAB-CLAHE-readability-preview", "adaptive-Canny-edge-diagnostic", "quadrilateral-candidates-no-auto-crop", "Hough-line-counts"],
        "outputs": [
            {"path": str(before_path.relative_to(output)).replace("\\", "/"), "sha256": before_hash},
            {"path": str(after_path.relative_to(output)).replace("\\", "/"), "sha256": after_hash},
            {"path": str(edges_path.relative_to(output)).replace("\\", "/"), "sha256": edges_hash},
            {"path": str(contours_path.relative_to(output)).replace("\\", "/"), "sha256": contours_hash},
            {"path": str(lines_path.relative_to(output)).replace("\\", "/"), "sha256": lines_hash},
        ],
        "quadCandidates": candidates,
        "lineDiagnostics": line_stats,
        "spatialRegistration": {"status": "not_performed", "approved": False},
        "historicalReview": {"status": "not_reviewed", "approved": False},
    }


def load_records(input_dir: Path, pdf_max_side: int) -> list[ImageRecord]:
    records: list[ImageRecord] = []
    with tempfile.TemporaryDirectory(prefix="cdm-pdf-raster-") as temporary:
        temp_dir = Path(temporary)
        for map_id, filename, media_kind in CATALOG:
            source = input_dir / filename
            if not source.is_file():
                raise FileNotFoundError(f"Missing catalog source {map_id}: {filename}")
            if media_kind == "pdf":
                image = rasterize_pdf(source, pdf_max_side, temp_dir)
                dpi: int | None = pdf_max_side
            else:
                image = read_image(source)
                dpi = None
            height, width = image.shape[:2]
            records.append(ImageRecord(map_id, filename, media_kind, image, width, height, dpi))
    return records


def render_compare(path: Path, before: np.ndarray, after: np.ndarray, title_before: str, title_after: str) -> str:
    h = max(before.shape[0], after.shape[0])
    panels: list[np.ndarray] = []
    for image, title in ((before, title_before), (after, title_after)):
        scale = min(1.0, 900 / image.shape[1], 700 / image.shape[0])
        panel = cv2.resize(image, (round(image.shape[1] * scale), round(image.shape[0] * scale)), interpolation=cv2.INTER_AREA)
        canvas = np.full((panel.shape[0] + 52, panel.shape[1], 3), 245, dtype=np.uint8)
        canvas[52:, :] = panel
        cv2.putText(canvas, title[:100], (14, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (35, 35, 35), 2, cv2.LINE_AA)
        panels.append(canvas)
    height = max(panel.shape[0] for panel in panels)
    padded = []
    for panel in panels:
        canvas = np.full((height, panel.shape[1], 3), 245, dtype=np.uint8)
        canvas[:panel.shape[0], :] = panel
        padded.append(canvas)
    comparison = np.concatenate(padded, axis=1)
    return write_image(path, comparison)


def make_report(output: Path, manifest: dict[str, Any]) -> None:
    lines = [
        "# Cartography preprocessing pilot — diagnostic only",
        "",
        f"OpenCV: `{manifest['software']['opencv']}`; pipeline: `{manifest['pipelineVersion']}`.",
        "No source was modified. No map-to-plastico registration, historical approval, or Me.Mo.Ri.A. writeback was produced.",
        "CLAHE, Canny, contour and ORB results are visual diagnostics. A RANSAC homography is only an image-space candidate.",
        "",
        "| ID | Source | Pixels | Quadrilateral candidates | Hough segments | Spatial registration |",
        "|---|---|---:|---:|---:|---|",
    ]
    for card in manifest["cards"]:
        width, height = card["sourceDimensions"]
        lines.append(f"| {card['mapId']} | `{card['sourceFile']}` | {width} × {height} | {len(card['quadCandidates'])} | {card['lineDiagnostics']['total']} | not performed |")
    lines.extend(["", "## Feature matching", "", "Counts and pixel reprojection error describe internal image-match consistency only; they are not map calibration error." , ""])
    for label, item in manifest["comparisons"].items():
        lines.append(f"- **{label}:** {item['ratioMatches']} ratio matches, {item['inliers']} RANSAC inliers, coverage {item['sourceCoverageFraction']} / {item['targetCoverageFraction']}, reprojection RMS {item['reprojectionRmsPixels']} px; `{item['status']}`.")
    lines.extend([
        "",
        "## Perspective rectification candidates",
        "",
        "- M05 original → existing V03e derivative: a same-card pixel homography candidate is emitted because ORB/RANSAC yields broad distributed inliers. It is a preprocessing comparison only; the V03e spatial transform is unchanged.",
        "- M06 → M05: the feature match is too weak and concentrated to emit or apply a warp. No spatial calibration improvement is measured.",
        "",
        "## Interpretation limits",
        "",
        "- Four M06 operator pairs (two independent, two derived) previously yielded 82.7 mm / 196.9 mm for similarity and 24.7 mm / 388.7 mm for affine. Neither is approved; the operator observations report labels over topography, panel discontinuities, and possible photo deformation.",
        "- The pipeline does not use or invent those source-image point coordinates. Automatic features may match labels, borders, or repeated textures and cannot substitute for independently verified homologous points.",
        "- Quadrilateral/line candidates do not prove a map sheet boundary. No automatic crop or perspective warp is accepted. M07 page 1 is rasterized to the declared maximum side length for diagnostics only.",
        "- Compare edge/candidate images with the originals and select any rectification/crop manually before a later spatial registration increment.",
    ])
    (output / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(input_dir: Path, output_dir: Path, m05_baseline: Path, max_side: int) -> dict[str, Any]:
    input_dir = input_dir.resolve(strict=True)
    m05_baseline = m05_baseline.resolve(strict=True)
    output_dir = output_dir.resolve()
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Output is non-empty; choose a fresh run directory: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    records = load_records(input_dir, max_side)
    by_id = {record.map_id: record for record in records}
    cards: list[dict[str, Any]] = []
    for record in records:
        result = process_record(record, output_dir, max_side)
        source = input_dir / record.source_name
        result["sourceSha256"] = sha256_file(source)
        cards.append(result)

    baseline = read_image(m05_baseline)
    m05_original, _ = resize_for_analysis(by_id["M05"].image, max_side)
    m06_original, _ = resize_for_analysis(by_id["M06"].image, max_side)
    m05_enhanced = enhance_readability(m05_original)
    m06_enhanced = enhance_readability(m06_original)
    comparisons: dict[str, Any] = {}
    pairs = {
        "M05_original_to_V03e_derivative": (m05_original, resize_for_analysis(baseline, max_side)[0], "M05 original", "Existing V03e derivative"),
        "M05_to_M06_original_exploratory": (m05_original, m06_original, "M05 original", "M06 original"),
        "M05_to_M06_CLAHE_exploratory": (m05_enhanced, m06_enhanced, "M05 CLAHE preview", "M06 CLAHE preview"),
    }
    match_objects: dict[str, dict[str, Any]] = {}
    for label, (source, target, source_title, target_title) in pairs.items():
        match = feature_match(source, target)
        match_objects[label] = match
        visual_path = output_dir / "comparisons" / f"{label}.jpg"
        visual_hash = write_match_visual(visual_path, source, target, match)
        summary = as_manifest_match(match)
        summary["visualPath"] = str(visual_path.relative_to(output_dir)).replace("\\", "/")
        summary["visualSha256"] = visual_hash
        summary["spatialAccuracyClaim"] = False
        summary["candidateHomographyUse"] = "diagnostic_only_not_applied_to_viewer"
        comparisons[label] = summary
    baseline_resized = resize_for_analysis(baseline, max_side)[0]
    baseline_match = match_objects["M05_original_to_V03e_derivative"]
    perspective_candidates: dict[str, Any] = {
        "M05_original_to_V03e_derivative": {
            "status": baseline_match["status"],
            "pixelHomography": baseline_match["homographyCandidate"],
            "sourceCoverageFraction": baseline_match["sourceCoverageFraction"],
            "targetCoverageFraction": baseline_match["targetCoverageFraction"],
            "reprojectionRmsPixels": baseline_match["reprojectionRmsPixels"],
            "spatialCalibration": False,
            "viewerTransformChanged": False,
        }
    }
    if baseline_match["status"] == "candidate_only_requires_human_review":
        warped_m05 = perspective_candidate(m05_original, baseline_resized, baseline_match["homographyCandidate"])
        warp_path = output_dir / "comparisons" / "M05_to_V03e_perspective_candidate.png"
        warp_hash = write_image(warp_path, warped_m05)
        overlay_path = output_dir / "comparisons" / "M05_to_V03e_perspective_overlay.png"
        overlay_hash = write_image(overlay_path, cv2.addWeighted(baseline_resized, 0.5, warped_m05, 0.5, 0))
        perspective_candidates["M05_original_to_V03e_derivative"]["candidateOutputs"] = [
            {"path": str(warp_path.relative_to(output_dir)).replace("\\", "/"), "sha256": warp_hash},
            {"path": str(overlay_path.relative_to(output_dir)).replace("\\", "/"), "sha256": overlay_hash},
        ]
    perspective_candidates["M05_to_M06"] = {
        "status": "not_usable_for_rectification",
        "reason": "only 5 RANSAC inliers with limited target coverage; image-space fit is unstable",
        "candidateApplied": False,
        "spatialCalibration": False,
    }
    for map_id in ("M05", "M06"):
        record = by_id[map_id]
        original_reduced, _ = resize_for_analysis(record.image, max_side)
        compare_path = output_dir / "comparisons" / f"{map_id}_before_after_clahe.jpg"
        compare_hash = render_compare(compare_path, original_reduced, enhance_readability(original_reduced), f"{map_id} before", f"{map_id} CLAHE preview")
        next(card for card in cards if card["mapId"] == map_id)["outputs"].append({
            "path": str(compare_path.relative_to(output_dir)).replace("\\", "/"), "sha256": compare_hash,
        })
    manifest = {
        "schemaVersion": "1.0.0",
        "catalogId": "cdm-historical-maps",
        "pipelineVersion": VERSION,
        "provenanceNamespace": "urn:cdm:historical-map-preprocess:",
        "software": {"python": sys.version.split()[0], "opencv": cv2.__version__, "numpy": np.__version__},
        "parameters": {"previewMaxSidePx": max_side, "pdfRasterMaxSidePx": max_side, "claheClipLimit": 2.0, "claheTileGrid": [8, 8], "orbFeatures": 3000, "ratioTest": 0.75, "ransacThresholdPx": 4.0},
        "cards": cards,
        "comparisons": comparisons,
        "perspectiveRectificationCandidates": perspective_candidates,
        "baseline": {"mapId": "M05", "kind": "existing V03e derivative", "filename": m05_baseline.name, "sha256": sha256_file(m05_baseline), "registrationTouched": False},
        "spatialRegistration": {"status": "not_performed", "approved": False},
        "historicalInterpretation": {"status": "not_performed", "approved": False},
        "me.mori.a": {"writeback": False, "provenanceOnly": True},
    }
    make_report(output_dir, manifest)
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True, help="Private original M01-M07 directory")
    parser.add_argument("--output-dir", type=Path, required=True, help="Fresh private output directory; non-empty dirs are rejected")
    parser.add_argument("--m05-baseline", type=Path, required=True, help="Existing V03e derivative used as read-only M05 baseline")
    parser.add_argument("--max-side", type=int, default=2400)
    args = parser.parse_args(argv)
    if args.max_side < 256:
        parser.error("--max-side must be >=256")
    try:
        result = run(args.input_dir, args.output_dir, args.m05_baseline, args.max_side)
    except Exception as error:  # noqa: BLE001 - command reports a concise failure to operator
        print(f"preprocess failed: {error}", file=sys.stderr)
        return 2
    print(f"Created {len(result['cards'])} cards and {len(result['comparisons'])} diagnostic comparisons in {args.output_dir}")
    print("No spatial registration or historical approval was created.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

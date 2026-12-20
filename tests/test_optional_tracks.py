from hashlib import sha256
import contextlib
import io
import json
from pathlib import Path
import struct
import tempfile
import unittest

from camalanca.client import ClientError
from camalanca.cli import main
from camalanca.digital_twin import check_twin
from camalanca.mcp import PreviewAdapter
from camalanca.metrics import audit_editorial_study, compare_editorial_study, compare_editorial_times
from camalanca.release import digest


class OptionalTracksTest(unittest.TestCase):
    def test_study_reports_paired_coverage_without_pooling_unmatched_tasks(self):
        paired = {"task_id": "paired", "manual": [{"sample_id": "a", "seconds": 10, "quality_reviewed": True}],
                  "assisted": [{"sample_id": "a", "seconds": 15, "quality_reviewed": True}]}
        unpaired = {"task_id": "other", "manual": [{"seconds": 10, "quality_reviewed": True}],
                    "assisted": [{"seconds": 5, "quality_reviewed": True}]}
        result = compare_editorial_study({"tasks": [paired, unpaired]})
        self.assertEqual(result["paired_coverage"], {"tasks": 1, "total_tasks": 2, "faster": 0,
                                                     "unchanged": 0, "slower": 1})

    def test_audit_binds_all_paired_samples_to_evidence(self):
        task = {"task_id": "edit", "manual": [{"sample_id": "a", "seconds": 10, "quality_reviewed": True}],
                "assisted": [{"sample_id": "a", "seconds": 8, "quality_reviewed": True}]}
        study = {"tasks": [task]}
        envelope = {"study": study, "study_sha256": digest(study), "protocol": "protocol-1",
                    "evidence": {"edit": {"a": {"manual": "m1", "assisted": "a1"}}}}
        self.assertEqual(audit_editorial_study(envelope)["evidence"], "consistent")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "study.json"
            path.write_text(json.dumps(envelope), encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(["timing-audit", str(path)]), 0)
            self.assertEqual(json.loads(output.getvalue())["data"]["evidence"], "consistent")
        for invalid in (dict(envelope, study_sha256="0" * 64), dict(envelope, evidence={}),
                        dict(envelope, protocol=""),
                        dict(envelope, evidence={"edit": {"a": {"manual": "m1"}}})):
            with self.assertRaises(ClientError):
                audit_editorial_study(invalid)

    def test_study_keeps_tasks_separate(self):
        task = {"task_id": "edit", "manual": [{"seconds": 100, "quality_reviewed": True}],
                "assisted": [{"seconds": 60, "quality_reviewed": True}]}
        result = compare_editorial_study({"tasks": [task, dict(task, task_id="review")]})
        self.assertEqual(result["sum_of_task_medians_seconds"], {"manual": 200, "assisted": 120})
        self.assertEqual(result["difference_seconds"], 80)
        with self.assertRaises(ClientError):
            compare_editorial_study({"tasks": [task, task]})
    def test_paired_distribution_shows_regressions(self):
        data = {"task_id": "fixture",
                "manual": [{"sample_id": key, "seconds": seconds, "quality_reviewed": True}
                           for key, seconds in (("a", 100), ("b", 50), ("c", 30))],
                "assisted": [{"sample_id": key, "seconds": seconds, "quality_reviewed": True}
                             for key, seconds in (("a", 60), ("b", 60), ("c", 30))]}
        self.assertEqual(compare_editorial_times(data)["paired_distribution"],
                         {"faster": 1, "unchanged": 1, "slower": 1, "range_saved_seconds": [-10, 40]})
    def test_paired_timing_requires_matching_unique_samples(self):
        manual = [{"sample_id": "a", "seconds": 100, "quality_reviewed": True},
                  {"sample_id": "b", "seconds": 200, "quality_reviewed": True}]
        assisted = [{"sample_id": "b", "seconds": 120, "quality_reviewed": True},
                    {"sample_id": "a", "seconds": 80, "quality_reviewed": True}]
        data = {"task_id": "fixture", "manual": manual, "assisted": assisted}
        self.assertEqual(compare_editorial_times(data)["paired"], {"count": 2, "median_saved_seconds": 50})
        for rows in ([assisted[0]], [assisted[0], assisted[0]],
                     [assisted[0], {"seconds": 80, "quality_reviewed": True}]):
            with self.assertRaises(ClientError):
                compare_editorial_times(dict(data, assisted=rows))

    def test_timing_comparison_requires_reviewed_measurements(self):
        data = {"task_id": "fixture", "manual": [{"seconds": 100, "quality_reviewed": True}],
                "assisted": [{"seconds": 60, "quality_reviewed": True}]}
        self.assertEqual(compare_editorial_times(data)["time_saved_percent"], 40)
        data["assisted"][0]["quality_reviewed"] = False
        with self.assertRaises(ClientError):
            compare_editorial_times(data)

    def test_mcp_only_reads_approved_root(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "source.json").write_text(json.dumps({
                "source_id": "fixture", "slug": "fixture", "title": "Fixture", "type": "mostra",
                "summary": "Summary", "markdown": "Testo di prova."}), encoding="utf-8")
            adapter = PreviewAdapter(root)
            def call(source):
                return adapter.dispatch({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                         "params": {"name": "editorial_preview", "arguments": {"source": source}}})
            self.assertFalse(call("source.json")["result"]["isError"])
            self.assertTrue(call("../source.json")["result"]["isError"])
            self.assertEqual(adapter.dispatch({"jsonrpc": "2.0", "id": 2, "method": "write"})["error"]["code"], -32601)

    def test_glb_checks_hash_size_and_supplied_scale(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.glb"
            chunk = json.dumps({"asset": {"version": "2.0"}, "meshes": [{}]}).encode()
            chunk += b" " * (-len(chunk) % 4)
            raw = struct.pack("<4sII", b"glTF", 2, 20 + len(chunk)) + struct.pack("<II", len(chunk), 0x4E4F534A) + chunk
            path.write_bytes(raw)
            evidence = {"sha256": sha256(raw).hexdigest(), "measured_cm": [224, 137], "tolerance_cm": 1,
                        "scale_reference": "fixture-scale", "rights_reference": "fixture-rights",
                        "max_bytes": 1000, "performance_reference": "fixture-budget"}
            self.assertEqual(check_twin(path, evidence)["visual_validation"], "required")
            for change in ({"sha256": "0" * 64}, {"measured_cm": [200, 137]}, {"max_bytes": 12},
                           {"rights_reference": ""}):
                with self.subTest(change=change), self.assertRaises(ClientError):
                    check_twin(path, dict(evidence, **change))


if __name__ == "__main__":
    unittest.main()

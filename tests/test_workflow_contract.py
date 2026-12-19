"""Offline regression checks for the declared CI and no-deploy probe."""
from pathlib import Path
import re
import unittest

_ROOT = Path(__file__).resolve().parents[1]


class WorkflowContractTest(unittest.TestCase):
    def test_ci_has_read_only_permissions_and_no_deployment_secrets(self):
        text = (_ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^permissions:\s*\n\s+contents: read\s*$")
        self.assertNotRegex(text, r"\bsecrets\s*\.")
        self.assertIn("persist-credentials: false", text)
        self.assertNotRegex(text, r"(?m)^\s+environment:\s*")

    def test_probe_is_manual_main_only_and_has_no_checkout_or_secrets(self):
        text = (_ROOT / ".github/workflows/environment-gate-probe.yml").read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", text)
        self.assertNotRegex(text, r"(?m)^\s+(push|pull_request|schedule):")
        self.assertIn("github.ref == 'refs/heads/main'", text)
        self.assertIn("permissions: {}", text)
        self.assertNotRegex(text, r"\bsecrets\s*\.|(?m:^\s+uses:)")
        self.assertEqual(len(re.findall(r"(?m)^\s+run:", text)), 1)

    def test_probe_targets_only_declared_environments_without_deployment(self):
        text = (_ROOT / ".github/workflows/environment-gate-probe.yml").read_text(encoding="utf-8")
        options = re.search(r"(?m)^        options:\n((?:          - [^\n]+\n)+)", text)
        self.assertIsNotNone(options)
        self.assertEqual(re.findall(r"- (\w+)", options.group(1)), ["staging", "production"])
        self.assertRegex(text, r"environment:\s*\n\s+name: \$\{\{ inputs.target \}\}")
        self.assertIn("cancel-in-progress: false", text)
        self.assertIn("group: environment-gate-probe-" + "$" + "{{ inputs.target }}", text)
        self.assertIn("timeout-minutes: 2", text)
        script = text.split("        run: |\n", 1)[1].strip()
        self.assertEqual(script, "printf 'Reached GitHub environment gate: %s\\n' \"$TARGET_ENVIRONMENT\"")

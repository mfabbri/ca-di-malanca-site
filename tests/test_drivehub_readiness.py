import hashlib
import unittest

from camalanca.drivehub_readiness import (
    permission_state, replacement_readiness, render_state, verify_file_bytes,
)


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.permissions = [{"type": "user", "id": "owner", "role": "owner"}]
        self.allowed = {"owner"}
        self.binding = {"file_id": "file", "module_id": 5, "revision": "a" * 64}

    def test_permissions(self):
        self.assertEqual(permission_state(self.permissions, self.allowed), "restricted")
        for extra, state in [
            ({"type": "anyone"}, "public_link"),
            ({"type": "domain"}, "unapproved"),
            ({"type": "user", "id": "other", "role": "reader"}, "unapproved"),
        ]:
            self.assertEqual(permission_state(self.permissions + [extra], self.allowed), state)
        self.assertEqual(permission_state([], self.allowed), "unknown")

    def test_bytes_require_matching_digest(self):
        expected = hashlib.sha256(b"image").hexdigest()
        self.assertTrue(verify_file_bytes(b"image", expected))
        self.assertFalse(verify_file_bytes(b"other", expected))
        with self.assertRaises(ValueError):
            verify_file_bytes(b"image", "invalid")

    def test_render_requires_bound_cold_and_warm_observations(self):
        cold = dict(self.binding, cache="cold", visible=True, authenticated=True)
        warm = dict(cold, cache="warm")
        check = lambda rows: render_state(rows, **self.binding)
        self.assertEqual(check([warm]), "incomplete")
        self.assertEqual(check([cold, warm]), "verified")
        self.assertEqual(check([dict(cold, visible=False), warm]), "failed")
        for rows in ([cold, cold], [dict(cold, module_id=9)]):
            with self.assertRaises(ValueError):
                check(rows)

    def test_readiness_never_authorizes_writes(self):
        args = dict(permissions=self.permissions, allowed_users=self.allowed,
                    bytes_match=True, rendering="verified", revision_matches=True,
                    backup_verified=True)
        self.assertEqual(replacement_readiness(**args)["state"], "ready_for_review")
        for key, value in [("bytes_match", False), ("rendering", "incomplete"),
                           ("revision_matches", False), ("backup_verified", False)]:
            result = replacement_readiness(**dict(args, **{key: value}))
            self.assertEqual(result["state"], "blocked")
            self.assertFalse(result["write_authorized"])
        self.assertFalse(replacement_readiness(**args)["write_authorized"])

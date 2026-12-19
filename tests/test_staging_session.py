import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from camalanca.cli import main
from camalanca.client import ClientError
from camalanca.staging import verify_staging_identity
from camalanca.staging_session import load_staging_session, read_dpapi_credential


class StagingSessionTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.credential = self.root / "credential.xml"
        self.credential.write_text('''<Objs xmlns="http://schemas.microsoft.com/powershell/2004/04">
          <Obj><TN><T>System.Management.Automation.PSCredential</T></TN><Props>
          <S N="UserName">fixture</S><SS N="Password">0102</SS></Props></Obj></Objs>''', encoding="utf-8")
        self.index = self.root / "index.json"
        self.site = "https://example.test/staging"
        self.index.write_text(json.dumps({"target": {"environment": "staging", "expected_site_base": self.site,
                                                     "expected_origin": "https://example.test"},
                                          "local_files": {"credential": str(self.credential)}}), encoding="utf-8")

    def test_pinned_site_is_required_before_credential_loading(self):
        with patch("camalanca.staging_session.read_dpapi_credential") as read:
            for other in ("https://example.test", "https://example.test/production", "https://other.test/staging"):
                with self.assertRaises(ClientError):
                    load_staging_session(self.index, other)
            read.assert_not_called()
            target, credentials = load_staging_session(self.index, self.site)
            self.assertEqual(target.wordpress_url, self.site)
            read.assert_not_called()
            credentials()
            read.assert_called_once()

    def test_clixml_uses_only_protected_password(self):
        decrypt = Mock(return_value="fixture-password")
        self.assertEqual(read_dpapi_credential(self.credential, unprotect=decrypt), ("fixture", "fixture-password"))
        decrypt.assert_called_once_with(bytes.fromhex("0102"))
        self.credential.write_text('<Objs xmlns="http://schemas.microsoft.com/powershell/2004/04"><Obj /></Objs>')
        with self.assertRaises(ClientError):
            read_dpapi_credential(self.credential, unprotect=decrypt)

    def test_identity_check_reads_no_pages(self):
        target, _ = load_staging_session(self.index, self.site)
        responses = [{"url": self.site, "home": self.site, "namespaces": ["wp/v2"]},
                     {"username": "fixture", "capabilities": {"edit_pages": True}}]
        connections = []
        for data in responses:
            connection = Mock()
            response = connection.getresponse.return_value
            response.status = 200
            response.getheaders.return_value = [("Content-Type", "application/json")]
            response.read.return_value = json.dumps(data).encode()
            connections.append(connection)
        connect = Mock(side_effect=connections)
        result = verify_staging_identity(target, lambda: ("fixture", "mockpassword"), connect=connect)
        self.assertTrue(result["edit_pages"])
        self.assertEqual(connect.call_count, 2)
        self.assertTrue(all(c.request.call_args.args[0] == "GET" for c in connections))

    def test_cli_requires_explicit_live_flag(self):
        with self.assertRaises(SystemExit), patch("sys.stderr"):
            main(["staging-check", "--session-index", str(self.index), "--expected-site", self.site])

    def test_cli_resolves_index_from_environment_with_explicit_override(self):
        args = ["staging-check", "--expected-site", self.site, "--live"]
        with patch.dict(os.environ, {"CDM_SESSION_INDEX": str(self.index)}), \
                patch("camalanca.cli.load_staging_session", return_value=("target", "credentials")) as load, \
                patch("camalanca.cli.verify_staging_identity", return_value={}), patch("builtins.print"):
            self.assertEqual(main(args), 0)
            load.assert_called_with(self.index, self.site)
            self.assertEqual(main(args + ["--session-index", str(self.root / "other.json")]), 0)
            load.assert_called_with(self.root / "other.json", self.site)

    def test_cli_missing_index_stops_before_network(self):
        with patch.dict(os.environ, {"CDM_SESSION_INDEX": ""}), \
                patch("camalanca.cli.verify_staging_identity") as verify, patch("sys.stderr"):
            self.assertEqual(main(["staging-check", "--expected-site", self.site, "--live"]), 1)
            verify.assert_not_called()

    def test_page_cli_requires_explicit_scope_and_live_flag(self):
        args = ["staging-page-check", "--expected-site", self.site, "--page-id", "7"]
        with patch("sys.stderr"), self.assertRaises(SystemExit):
            main(args)
        with patch.dict(os.environ, {"CDM_SESSION_INDEX": str(self.index)}), \
                patch("camalanca.cli.load_staging_session", return_value=("target", "credentials")), \
                patch("camalanca.cli.verify_staging_page", return_value={"page_read": "verified"}) as verify, \
                patch("builtins.print"):
            self.assertEqual(main(args + ["--live"]), 0)
            verify.assert_called_once_with("target", 7, "credentials")

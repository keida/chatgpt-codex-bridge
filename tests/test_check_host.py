"""Exercise the host diagnostic's JSON contract without a live Desktop."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
with patch.object(sys, "path", [str(REPO / "skills/chatgpt-codex-bridge/scripts"), *sys.path]):
    import check_host


class HostCheckTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.root = self.home / "Documents/D-AI-Handoff-Lab/chatgpt-codex-bridge-v01-20261128"
        self.root.mkdir(parents=True)
        (self.root / "README.md").write_text("offline fixture")
        for name in check_host.SOURCE_HASHES:
            shutil.copyfile(REPO / "runtime" / name, self.root / name)
        for relative in check_host.POLICY_FILES:
            path = self.home / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("offline fixture")

    def report(self, *args, env_root=None, denied=False):
        # Only the Windows identity and package query need stand-ins.
        output = io.StringIO()
        with patch.dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home)), \
                patch.object(sys, "argv", ["check_host.py", *args]), \
                patch.object(check_host, "identity", return_value="interactive") as identity, \
                patch.object(check_host, "codex_package", return_value={}) as package, \
                contextlib.redirect_stdout(output):
            os.environ.pop("CHATGPT_CODEX_BRIDGE_HOME", None)
            if env_root is not None:
                os.environ["CHATGPT_CODEX_BRIDGE_HOME"] = env_root
            if denied:
                identity.side_effect = RuntimeError("identity denied")
            check_host.main()
            if denied:
                package.assert_not_called()
        return json.loads(output.getvalue())

    def test_only_omitted_root_uses_default(self):
        (self.root / "evidence").mkdir()
        self.assertEqual(self.report()["status"], "HOST_PREREQUISITES_PRESENT")
        for report in (self.report("--bridge-home="), self.report(env_root="")):
            self.assertIsNone(report["bridgeHome"])
            self.assertEqual(report["status"], "HOLD_HOST_PREREQUISITES")
        explicit = self.report("--bridge-home", str(self.root), env_root="invalid")
        self.assertEqual(explicit["status"], "HOST_PREREQUISITES_PRESENT")

    def test_redirected_ledger_is_rejected(self):
        other = self.home / "other"
        other.mkdir()
        ledger = self.root / "evidence"
        if os.name == "nt":
            import _winapi
            _winapi.CreateJunction(str(other), str(ledger))
        else:
            ledger.symlink_to(other, target_is_directory=True)
        report = self.report()
        self.assertEqual(report["status"], "HOLD_HOST_PREREQUISITES")
        self.assertEqual([c["name"] for c in report["checks"] if not c["passed"]], ["runtime.evidence"])

    def test_failed_identity_stops_before_host_access(self):
        report = self.report(denied=True)
        self.assertEqual(report["status"], "HOLD_HOST_PREREQUISITES")
        self.assertEqual([c["name"] for c in report["checks"]], ["windows.identity"])

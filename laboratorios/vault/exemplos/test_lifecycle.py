import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from urllib.error import HTTPError
from backend import consultar
from lifecycle import AppRoleProvider
from operations import destination, audit, VALUES

def auth(token="fake-token", ttl=10, renewable=True):
    return {"auth":{"client_token":token,"lease_duration":ttl,"renewable":renewable}}

def secret(value=VALUES["1"]):
    return {"data":{"data":{"api_key":value}}}

class LifecycleTest(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.clock = lambda: self.now
        self.request = Mock()
        self.provider = AppRoleProvider(self.request, "fake-role", "fake-secret-id", self.clock)
    def test_login_once_and_renew(self):
        self.request.side_effect = [auth(), secret(), secret(), auth("renewed"), secret()]
        self.assertEqual(consultar(self.provider), {"status":"AUTHORIZED"})
        self.now = 2
        self.assertEqual(consultar(self.provider), {"status":"AUTHORIZED"})
        self.now = 7
        self.assertEqual(consultar(self.provider), {"status":"AUTHORIZED"})
        paths = [x.args[0] for x in self.request.call_args_list]
        self.assertEqual(paths.count("/v1/auth/approle/login"), 1)
        self.assertEqual(paths.count("/v1/auth/token/renew-self"), 1)
        self.assertEqual(self.request.call_args.kwargs["token"], "renewed")
        self.assertIsNone(self.provider.bootstrap)
    def test_expired_no_relogin(self):
        self.request.side_effect = [auth(), secret()]
        consultar(self.provider)
        self.now = 10
        self.assertEqual(consultar(self.provider), {"status":"DENIED"})
        self.assertEqual(self.request.call_count, 2)
    def test_revoked_no_relogin(self):
        error = HTTPError("http://localhost", 403, "denied", {}, None)
        self.request.side_effect = [auth(), secret(), error]
        consultar(self.provider)
        self.assertEqual(consultar(self.provider), {"status":"DENIED"})
        self.assertEqual(consultar(self.provider), {"status":"DENIED"})
        self.assertEqual(self.request.call_count, 3)
    def test_renew_failure_blocks(self):
        self.request.side_effect = [auth(), secret(), OSError("secret-in-error")]
        consultar(self.provider)
        self.now = 7
        self.assertEqual(consultar(self.provider), {"status":"UNAVAILABLE"})
        self.assertEqual(consultar(self.provider), {"status":"DENIED"})
        self.assertIsNone(self.provider.token)
    def test_nonrenewable_expires(self):
        self.request.side_effect = [auth(renewable=False), secret(), secret()]
        consultar(self.provider)
        self.now = 7
        self.assertEqual(consultar(self.provider), {"status":"AUTHORIZED"})
        self.now = 10
        self.assertEqual(consultar(self.provider), {"status":"DENIED"})
        self.assertEqual(self.request.call_count, 3)
    def test_rotation_denies_old_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            version = Path(tmp) / "target-version"
            version.write_text("1")
            target = destination(version)
            old = Mock(read=Mock(return_value=VALUES["1"]))
            new = Mock(read=Mock(return_value=VALUES["2"]))
            self.assertEqual(consultar(old, target), {"status":"AUTHORIZED"})
            version.write_text("2")
            self.assertEqual(consultar(old, target), {"status":"DENIED"})
            self.assertEqual(consultar(new, target), {"status":"AUTHORIZED"})
    def test_invalid_target_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(consultar(Mock(read=Mock(return_value=VALUES["1"])),
                             destination(Path(tmp) / "missing")), {"status":"UNAVAILABLE"})
    def test_audit_allowlist(self):
        out = io.StringIO()
        audit("private-token", 0, lambda: 0.1, out)
        event = json.loads(out.getvalue())
        self.assertEqual(event["result"], "UNAVAILABLE")
        self.assertEqual(set(event), {"event_id","timestamp","operation","result","duration_ms"})
        self.assertNotIn("private-token", out.getvalue())

if __name__ == "__main__":
    unittest.main()

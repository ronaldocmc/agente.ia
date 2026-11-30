"""Integração real em cofre DEV descartável, nunca executar em produção."""
import os
import tempfile
import unittest
from pathlib import Path
from urllib.error import HTTPError
from backend import bao_request, consultar
from lifecycle import AppRoleProvider
from operations import destination, VALUES

class OpenBaoRealTest(unittest.TestCase):
    def test_lifecycle(self):
        self.assertEqual(os.environ.get("AGENTEIA_DISPOSABLE_BAO"), "yes")
        self.assertEqual(os.environ.get("BAO_ADDR"), "http://127.0.0.1:8200")
        root = os.environ["LAB_BAO_ROOT"]
        def admin(path, payload=None):
            return bao_request(path, token=root, payload=payload)
        admin("/v1/secret/data/agenteia-lab/fctia", {"data":{"api_key":VALUES["1"]}})
        policy = Path(__file__).with_name("approle-policy.hcl").read_text()
        admin("/v1/sys/policies/acl/agenteia-lab-approle", {"policy":policy})
        admin("/v1/sys/auth/approle", {"type":"approle"})
        admin("/v1/auth/approle/role/agenteia-lab", {
            "token_policies":["agenteia-lab-approle"], "token_no_default_policy":True,
            "token_type":"service", "token_ttl":"60s", "token_max_ttl":"5m",
            "secret_id_ttl":"10m", "secret_id_num_uses":1})
        role = admin("/v1/auth/approle/role/agenteia-lab/role-id")["data"]["role_id"]
        # Endpoints de configuração podem retornar 204 sem JSON; o transporte trata esse caso.
        sid = admin("/v1/auth/approle/role/agenteia-lab/secret-id", {})["data"]["secret_id"]
        provider = AppRoleProvider(bao_request, role, sid)
        self.assertEqual(consultar(provider), {"status":"AUTHORIZED"})
        with self.assertRaises(HTTPError) as denied:
            bao_request("/v1/secret/data/agenteia-lab/outra-aplicacao", token=provider.token)
        self.assertEqual(denied.exception.code, 403)
        with self.assertRaises(HTTPError) as denied:
            bao_request("/v1/auth/approle/login", payload={"role_id":role,"secret_id":sid})
        self.assertIn(denied.exception.code, (400,403))
        # Força o gatilho local de renovação, sem simular a resposta do cofre.
        provider.renew_at = provider.clock()
        self.assertEqual(consultar(provider), {"status":"AUTHORIZED"})
        with tempfile.TemporaryDirectory() as tmp:
            version = Path(tmp) / "version"
            version.write_text("2")
            self.assertEqual(consultar(provider, destination(version)), {"status":"DENIED"})
            admin("/v1/secret/data/agenteia-lab/fctia", {"data":{"api_key":VALUES["2"]}})
            self.assertEqual(consultar(provider, destination(version)), {"status":"AUTHORIZED"})
        admin("/v1/auth/token/revoke", {"token":provider.token})
        self.assertEqual(consultar(provider), {"status":"DENIED"})
        self.assertEqual(consultar(provider), {"status":"DENIED"})
        print("OpenBao real: AppRole, uso único, isolamento, renovação, rotação e revogação verificados.")

if __name__ == "__main__":
    unittest.main()

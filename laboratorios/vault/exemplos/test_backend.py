import io
import json
import os
import threading
import unittest
from unittest.mock import patch, Mock
from http.server import HTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen
from backend import consultar, DemoProvider, OpenBaoProvider, handler, SYNTHETIC
from client import consultar_status

class TestBackend(unittest.TestCase):
    def test_demo(self):
        self.assertEqual(consultar(DemoProvider()), {"status": "AUTHORIZED"})
    def test_wrong_secret(self):
        self.assertEqual(consultar(Mock(read=Mock(return_value="secret-errado"))), {"status": "DENIED"})
    def test_exception_redacted(self):
        result = consultar(Mock(read=Mock(side_effect=RuntimeError("segredo-em-erro"))))
        self.assertEqual(result, {"status": "UNAVAILABLE"})
        self.assertNotIn("segredo-em-erro", str(result))
    def test_denied(self):
        error = HTTPError("http://127.0.0.1", 403, "denied", {}, None)
        self.assertEqual(consultar(Mock(read=Mock(side_effect=error))), {"status": "DENIED"})
    def test_openbao_mock(self):
        response = io.BytesIO(json.dumps({"data":{"data":{"api_key":SYNTHETIC}}}).encode())
        with patch.dict(os.environ, {"BAO_TOKEN":"synthetic-token", "BAO_ADDR":"http://127.0.0.1:8200"}), patch("backend.opener") as op:
            op.return_value.open.return_value = response
            self.assertEqual(consultar(OpenBaoProvider()), {"status": "AUTHORIZED"})
            request = op.return_value.open.call_args.args[0]
            self.assertTrue(request.full_url.endswith("/v1/secret/data/agenteia-lab/fctia"))
    def test_insecure_remote_rejected(self):
        with patch.dict(os.environ, {"BAO_ADDR":"http://example.invalid", "BAO_TOKEN":"fake"}), patch("backend.opener") as op:
            self.assertEqual(consultar(OpenBaoProvider()), {"status":"UNAVAILABLE"})
            op.assert_not_called()
    def test_http_boundary(self):
        server = HTTPServer(("127.0.0.1", 0), handler(DemoProvider()))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urlopen(f"http://127.0.0.1:{server.server_port}/consulta") as response:
                body = response.read().decode()
            self.assertEqual(json.loads(body), {"status":"AUTHORIZED"})
            self.assertNotIn(SYNTHETIC, body)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
    def test_client_rejects_unexpected_status(self):
        response = io.BytesIO(b'{"status":"secret-errado","api_key":"nao-expor"}')
        with patch("client.build_opener") as op:
            op.return_value.open.return_value = response
            self.assertEqual(consultar_status(), {"status":"UNAVAILABLE"})

if __name__ == "__main__":
    unittest.main()

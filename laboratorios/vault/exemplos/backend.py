"""Backend estritamente didático: não use credenciais reais."""
import argparse
import hmac
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import Request, build_opener, HTTPRedirectHandler, ProxyHandler
from urllib.parse import urlsplit
from urllib.error import HTTPError

SYNTHETIC = "agenteia-lab-sintetico"
PATH = "/v1/secret/data/agenteia-lab/fctia"
PORT = 8765

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def opener():
    return build_opener(ProxyHandler({}), NoRedirect())

class DemoProvider:
    def read(self):
        return SYNTHETIC

class OpenBaoProvider:
    def read(self):
        address = os.environ.get("BAO_ADDR", "http://127.0.0.1:8200").rstrip("/")
        parsed = urlsplit(address)
        if (not parsed.hostname or parsed.username or parsed.password or parsed.query
                or parsed.fragment or parsed.path
                or (parsed.scheme != "https" and not
                    (parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}))):
            raise ValueError("Endereço inválido")
        token = os.environ["BAO_TOKEN"]
        req = Request(address + PATH, headers={"X-Vault-Token": token})
        with opener().open(req, timeout=5) as response:
            data = json.load(response)
        value = data["data"]["data"]["api_key"]
        if not isinstance(value, str):
            raise ValueError("Tipo inválido")
        return value

def consultar(provider):
    try:
        value = provider.read()
        # Serviço de destino simulado: credencial usada apenas no backend.
        allowed = hmac.compare_digest(value.encode(), SYNTHETIC.encode())
        return {"status": "AUTHORIZED" if allowed else "DENIED"}
    except HTTPError as exc:
        return {"status": "DENIED" if exc.code in (401, 403) else "UNAVAILABLE"}
    except Exception:
        # Não retornar exceções, corpo HTTP, caminhos, tokens ou segredos.
        return {"status": "UNAVAILABLE"}

def handler(provider):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            result = consultar(provider) if self.path == "/consulta" else {"status": "DENIED"}
            code = 200 if self.path == "/consulta" else 404
            body = json.dumps(result).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def log_message(self, *args):
            pass
    return Handler

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True, choices=["demo", "openbao"])
    args = parser.parse_args()
    provider = DemoProvider() if args.mode == "demo" else OpenBaoProvider()
    print("Backend didático em 127.0.0.1:8765", flush=True)
    HTTPServer(("127.0.0.1", PORT), handler(provider)).serve_forever()

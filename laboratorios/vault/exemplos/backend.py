"""Backend estritamente didático: não use credenciais reais."""
import argparse
import json
import os
import time
from lifecycle import AppRoleProvider, SessionDenied
from operations import destination, audit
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

def bao_request(path, token=None, payload=None):
    address = os.environ.get("BAO_ADDR", "http://127.0.0.1:8200").rstrip("/")
    parsed = urlsplit(address)
    if (not parsed.hostname or parsed.username or parsed.password or parsed.query
            or parsed.fragment or parsed.path
            or (parsed.scheme != "https" and not
                (parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}))):
        raise ValueError("Endereço inválido")
    headers = {"X-Vault-Token": token} if token else {}
    body = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(payload).encode()
    req = Request(address + path, headers=headers, data=body)
    with opener().open(req, timeout=5) as response:
        if getattr(response, 'status', None) == 204:
            return {}
        return json.load(response)

class OpenBaoProvider:
    def read(self):
        data = bao_request(PATH, token=os.environ["BAO_TOKEN"])
        value = data["data"]["data"]["api_key"]
        if not isinstance(value, str):
            raise ValueError("Tipo inválido")
        return value

def consultar(provider, target=None):
    try:
        value = provider.read()
        # Serviço de destino simulado: credencial usada apenas no backend.
        allowed = (target or destination())(value)
        return {"status": "AUTHORIZED" if allowed else "DENIED"}
    except SessionDenied:
        return {"status": "DENIED"}
    except HTTPError as exc:
        return {"status": "DENIED" if exc.code in (401, 403) else "UNAVAILABLE"}
    except Exception:
        # Não retornar exceções, corpo HTTP, caminhos, tokens ou segredos.
        return {"status": "UNAVAILABLE"}

def handler(provider, target=None, audit_enabled=False):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            started = time.monotonic()
            result = consultar(provider, target) if self.path == "/consulta" else {"status": "DENIED"}
            if audit_enabled:
                audit(result["status"], started, time.monotonic)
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
    parser.add_argument("--mode", required=True, choices=["demo", "openbao", "approle"])
    parser.add_argument("--target-version-file")
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    if args.mode == "approle":
        provider = AppRoleProvider(bao_request, os.environ.pop("BAO_ROLE_ID"), os.environ.pop("BAO_SECRET_ID"))
    else:
        provider = DemoProvider() if args.mode == "demo" else OpenBaoProvider()
    print("Backend didático em 127.0.0.1:8765", flush=True)
    HTTPServer(("127.0.0.1", PORT), handler(provider, destination(args.target_version_file), args.audit)).serve_forever()

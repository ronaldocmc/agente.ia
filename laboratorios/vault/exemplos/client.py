"""Cliente sem acesso ao token do cofre, com operação fixa."""
import json
from urllib.request import build_opener, ProxyHandler, HTTPRedirectHandler

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def consultar_status() -> dict[str, str]:
    """Consulta o serviço didático e devolve somente um estado sanitizado."""
    try:
        with build_opener(ProxyHandler({}), NoRedirect()).open(
            "http://127.0.0.1:8765/consulta", timeout=8
        ) as response:
            status = json.load(response)["status"]
        if status in ("AUTHORIZED", "DENIED", "UNAVAILABLE"):
            return {"status": status}
    except Exception:
        pass
    return {"status": "UNAVAILABLE"}

if __name__ == "__main__":
    print(json.dumps(consultar_status()))

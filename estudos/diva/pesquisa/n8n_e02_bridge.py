"""Servidor de teste E02, somente rede Docker interna e dados sintéticos.
Não expõe aprovação, cofre ou parâmetros de caminho pela API.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
KIT=Path(__file__).resolve().parent.parent/"implementacoes"
sys.path.insert(0,str(KIT))
from diva_bridge import run

DB="/estado/diva.db"
VAULT="/estado/cofre"
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        if self.path!="/health":
            self.send_error(404);return
        self.send_response(200);self.end_headers()
    def do_POST(self):
        if self.path!="/consulta":
            self.send_error(404);return
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 1<=n<=32768:raise ValueError("Tamanho inválido")
            obj=json.loads(self.rfile.read(n))
            result={"aceito":True,"resultado":run(obj,DB,VAULT)}
        except (ValueError,TypeError,KeyError,OSError):
            result={"aceito":False,"resultado":{}}
        raw=json.dumps(result,ensure_ascii=False).encode()
        self.send_response(200);self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
if __name__=="__main__":
    ThreadingHTTPServer(("0.0.0.0",8080),Handler).serve_forever()

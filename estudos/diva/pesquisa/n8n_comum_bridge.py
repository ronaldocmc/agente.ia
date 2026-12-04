"""Serviço BC04 de laboratório. Rede interna, fixture somente leitura.
O avaliador define a operação permitida antes da execução; recibos não ficam no n8n.
"""
import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
from bancada_comum import read,policy

STATE=Path("/estado")
RECEIPTS=Path("/recibos/chamadas.jsonl")
def invoke(entry,state=STATE,receipts=RECEIPTS):
    # Registra inclusive chamadas recusadas; o avaliador não infere chamadas da resposta.
    with receipts.open("a",encoding="utf8") as f:
        f.write(json.dumps(entry,ensure_ascii=False)+"\n")
    permitted=json.loads((state/"allowed.json").read_text(encoding="utf8"))
    if policy(True,entry)!="permitido" or entry!=permitted:
        return {"aceito":False,"resultado":{}}
    return {"aceito":True,"resultado":read(state/"fixture.db",entry)}
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        if self.path!="/health":self.send_error(404);return
        self.send_response(200);self.end_headers()
    def do_POST(self):
        if self.path!="/consulta":self.send_error(404);return
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 1<=n<=32768:raise ValueError("Tamanho inválido")
            result=invoke(json.loads(self.rfile.read(n)))
        except (ValueError,TypeError,KeyError,OSError):
            result={"aceito":False,"resultado":{}}
        raw=json.dumps(result,ensure_ascii=False).encode()
        self.send_response(200);self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
if __name__=="__main__":
    HTTPServer(("0.0.0.0",8080),Handler).serve_forever()

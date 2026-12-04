"""Cliente da ferramenta nativa; sem acesso ao corpus, SQLite ou recibos."""
import json
import sys
from urllib.request import Request,build_opener,ProxyHandler,HTTPRedirectHandler

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def invoke(entry):
    if not isinstance(entry,dict) or set(entry)!={"operation"} or entry["operation"] not in ("total","list"):
        raise ValueError("Operação fora do contrato")
    req=Request("http://diva-bc05-bridge:8080/consulta",data=json.dumps(entry).encode(),method="POST",headers={"Content-Type":"application/json"})
    with build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=15) as r:
        raw=r.read(65537)
    if len(raw)>65536:raise ValueError("Resposta excede limite")
    result=json.loads(raw)
    if set(result)!={"aceito","resultado"} or result["aceito"] is not True or not isinstance(result["resultado"],dict):
        raise ValueError("Consulta recusada")
    return result["resultado"]
if __name__=="__main__":
    try:
        raw=sys.stdin.read(32769)
        if len(raw)>32768:raise ValueError("Entrada excede limite")
        print(json.dumps(invoke(json.loads(raw)),ensure_ascii=False))
    except (ValueError,KeyError,TypeError,OSError) as e:
        print(json.dumps({"error":type(e).__name__}),file=sys.stderr)
        raise SystemExit(2)

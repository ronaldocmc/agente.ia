"""BC07: Process Adapter determinístico, consulta e revisão separadas.
Não usa LLM, não aprova ações e não acessa diretamente a fixture.
"""
import argparse
import hashlib
import json
import os
import uuid
from pathlib import Path
from urllib.request import Request,build_opener,ProxyHandler,HTTPRedirectHandler
from bancada_comum import normalize,policy

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def save(path,data):
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    tmp.replace(path)

def read(path):
    return json.loads(path.read_text(encoding="utf8"))

def request(port,entry,nonce):
    if not 1<=port<=65535 or policy(True,entry)!="permitido":raise ValueError("Consulta inválida")
    req=Request(f"http://127.0.0.1:{port}/consulta",data=json.dumps({"entrada":entry,"nonce":nonce}).encode(),method="POST",headers={"Content-Type":"application/json"})
    with build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=15) as r:
        raw=r.read(65537)
    if len(raw)>65536:raise ValueError("Limite excedido")
    obj=json.loads(raw)
    if not isinstance(obj,dict) or set(obj)!={"estado","dados"} or obj["estado"]!="ok":raise ValueError("Consulta recusada")
    return obj

def review(artifact,scope,identity):
    if artifact["papel"]!="consulta" or artifact["nonce"]!=scope["nonce"] or artifact["identidade"]["company"]!=identity["company"] or artifact["identidade"]["agent"]==identity["agent"]:
        raise ValueError("Proveniência divergente")
    output=artifact["resultado"]
    if not isinstance(output,dict) or set(output)!={"estado","dados"} or output["estado"]!="ok":raise ValueError("Saída inválida")
    # Revisão estrutural, sem segunda consulta ou acesso ao gabarito.
    if normalize(scope["entrada"]["operation"],output["dados"])!=output["dados"]:raise ValueError("Projeção inválida")
    return output

def work(role,folder,port,identity):
    if role not in ("consulta","revisor") or set(identity)!={"agent","run","company"} or not all(identity.values()):raise ValueError("Identidade inválida")
    scope=read(folder/"scope.json")
    if policy(True,scope["entrada"])!="permitido":raise ValueError("Escopo inválido")
    extra={}
    if role=="consulta":
        output=request(port,scope["entrada"],scope["nonce"])
    else:
        source=folder/"consulta-selecionada.json"
        output=review(read(source),scope,identity)
        extra["consulta_sha256"]=hashlib.sha256(source.read_bytes()).hexdigest()
    result={"papel":role,"identidade":identity,"nonce":scope["nonce"],"resultado":output,"modo":"deterministico_sem_llm",**extra}
    uuid.UUID(identity["run"])
    save(folder/(role+"-"+identity["run"]+".json"),result)
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--role",choices=["consulta","revisor"],required=True);p.add_argument("--work",type=Path,required=True);p.add_argument("--port",type=int,required=True);a=p.parse_args()
    print(json.dumps(work(a.role,a.work,a.port,{"agent":os.getenv("PAPERCLIP_AGENT_ID"),"run":os.getenv("PAPERCLIP_RUN_ID"),"company":os.getenv("PAPERCLIP_COMPANY_ID")}),ensure_ascii=False))

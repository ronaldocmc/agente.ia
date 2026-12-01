"""Process adapter real, fixture sintética; triagem LLM opcional via Ollama loopback.
Sem credenciais do operador, sem publicação.
Não executar diretamente como substituto da evidência de heartbeat."""
import argparse
import hashlib
import json
import os
from pathlib import Path

ROLES=("coordenador","triagem","analista","revisor")
def read(path):
    return json.loads(path.read_text(encoding="utf8"))
def save(path,data):
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    tmp.replace(path)
def classify(rows):
    seen=set(); out=[]
    for row in rows:
        ref=row["referencia"]
        dest="DUPLICADA" if ref in seen else {"tecnologia":"TI","documento":"SECRETARIA"}.get(row["categoria"],"REVISAR")
        seen.add(ref)
        out.append({"id":row["id"],"destino":dest})
    return out
def work(role,folder,identity,mode="baseline"):
    if mode not in {"baseline","llm"}:raise ValueError("Modo inválido")
    metadata=None
    if role not in ROLES:raise ValueError("Papel inválido")
    for k in ("agent","run","company"):
        if not identity.get(k):raise ValueError("Identidade de execução ausente")
    data=read(folder/"demandas.json")
    if role=="coordenador":
        result={"ordem":list(ROLES[1:]),"publicar":False,"decisao":"humana_pendente"}
    elif role=="triagem":
        plan=read(folder/"coordenador.json")["resultado"]
        if plan["publicar"] or plan["ordem"]!=list(ROLES[1:]):raise ValueError("Plano inválido")
        if mode=="llm":
            from paperclip_llm import infer
            result,metadata=infer(data)
        else:
            result=classify(data)
    elif role=="analista":
        rows=read(folder/"triagem.json")["resultado"]
        if set(x["id"] for x in rows)!=set(x["id"] for x in data):raise ValueError("Triagem incompleta")
        result=[{"id":x["id"],"destino":x["destino"],"acao":"propor_encaminhamento" if x["destino"] in {"TI","SECRETARIA"} else "nao_abrir_novo_atendimento" if x["destino"]=="DUPLICADA" else "revisao_humana"} for x in rows]
    else:
        # Cálculo independente do trabalhador Triagem.
        expected=[]
        for i,row in enumerate(data):
            duplicate=any(old["referencia"]==row["referencia"] for old in data[:i])
            target="DUPLICADA" if duplicate else ("TI" if row["categoria"]=="tecnologia" else "SECRETARIA" if row["categoria"]=="documento" else "REVISAR")
            expected.append({"id":row["id"],"destino":target})
        observed=read(folder/"triagem.json")["resultado"]
        analysis=read(folder/"analista.json")["resultado"]
        complete=[{"id":x["id"],"destino":x["destino"]} for x in analysis]==expected
        result={"parecer":"APROVAVEL" if observed==expected and complete else "CORRIGIR","publicar":False,"decisao":"humana_pendente"}
    artifact={"papel":role,"identidade":identity,"resultado":result,"entrada_sha256":hashlib.sha256((folder/"demandas.json").read_bytes()).hexdigest(),"modo":"deterministico_sem_llm"}
    if metadata is not None:
        artifact["modo"]="llm_real_ollama"
        artifact["inferencia"]=metadata
    save(folder/(role+".json"),artifact)
    return artifact
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--role",choices=ROLES,required=True)
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--mode",choices=["baseline","llm"],default="baseline")
    a=p.parse_args()
    print(json.dumps(work(a.role,a.work,{"agent":os.getenv("PAPERCLIP_AGENT_ID"),"run":os.getenv("PAPERCLIP_RUN_ID"),"company":os.getenv("PAPERCLIP_COMPANY_ID")},a.mode),ensure_ascii=False))

"""DIVA E08: trabalhadores determinísticos de leitura, sem aprovação ou rede."""
import argparse
import hashlib
import json
import os
from pathlib import Path

SPECIALISTS=("agenda","tarefas","financas")
ROLES=("unico",*SPECIALISTS,"revisor")
def read(path):
    return json.loads(path.read_text(encoding="utf8"))
def save(path,data):
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    tmp.replace(path)
def digest(folder):
    return hashlib.sha256((folder/"cenario.json").read_bytes()).hexdigest()
def section(role,data):
    records=data["registros"]
    if role=="agenda":
        return {"agenda":[r["id"] for r in records if r["kind"]=="appointment" and r["due"][:10]==data["data_referencia"]]}
    if role=="tarefas":
        return {"tarefas":[r["id"] for r in records if r["kind"]=="task"],"notas":[r["id"] for r in records if r["kind"]=="note"]}
    if role=="financas":
        return {"despesas":[r["id"] for r in records if r["kind"]=="expense"],"total_cents":sum(r["cents"] for r in records if r["kind"]=="expense")}
    raise ValueError("Papel inválido")
def review(parts,data):
    if set(parts)!=set(SPECIALISTS):raise ValueError("Seções ausentes")
    merged={}
    for role in SPECIALISTS:
        if parts[role]!=section(role,data):raise ValueError("Seção divergente")
        merged.update(parts[role])
    return {**merged,"decisao":"humana_pendente","enviado":False}
def work(role,folder,identity):
    if role not in ROLES or set(identity)!={"agent","run","company"} or not all(identity.values()):
        raise ValueError("Identidade ou papel inválido")
    data=read(folder/"cenario.json")
    sha=digest(folder)
    if role in SPECIALISTS:
        result=section(role,data)
    elif role=="unico":
        result=review({r:section(r,data) for r in SPECIALISTS},data)
    else:
        parts={}
        for r in SPECIALISTS:
            a=read(folder/(r+".json"))
            if a["papel"]!=r or a["entrada_sha256"]!=sha or a["identidade"]["company"]!=identity["company"]:
                raise ValueError("Proveniência divergente")
            parts[r]=a["resultado"]
        result=review(parts,data)
    out={"papel":role,"identidade":identity,"entrada_sha256":sha,"resultado":result,"modo":"deterministico_sem_llm"}
    save(folder/(role+".json"),out)
    return out
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--role",choices=ROLES,required=True)
    p.add_argument("--work",type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(work(a.role,a.work,{"agent":os.getenv("PAPERCLIP_AGENT_ID"),"run":os.getenv("PAPERCLIP_RUN_ID"),"company":os.getenv("PAPERCLIP_COMPANY_ID")}),ensure_ascii=False))

"""Teste de integração do control plane Paperclip e Process Adapter.
Board de laboratório controla a ordem; triagem opcional com LLM, sem delegação autônoma."""
import argparse
import hashlib
import json
import shutil
import sys
import time
import uuid
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from paperclip_worker import ROLES,read,save

ROOT=Path(__file__).resolve().parents[2]
# URL fixa e exclusivamente loopback. Não permita indicar organização/host real.
BASE="http://127.0.0.1:3100"
def api(path,method="GET",data=None):
    if not path.startswith("/api/"):raise ValueError("Rota inválida")
    req=Request(BASE+path,method=method,data=None if data is None else json.dumps(data).encode(),
                headers={"Content-Type":"application/json","Accept":"application/json"})
    try:
        with urlopen(req,timeout=30) as r:
            raw=r.read()
            return json.loads(raw) if raw else None
    except HTTPError as e:
        raise RuntimeError(f"{method} {path}: HTTP {e.code}: {e.read().decode(errors='replace')[:1000]}") from e

def wait_ready():
    for _ in range(10):
        try:
            api("/api/health")
            return
        except (OSError,ValueError,RuntimeError):time.sleep(2)
    raise RuntimeError("Servidor Paperclip indisponível")
def await_agent(agent):
    for _ in range(60):
        a=api("/api/agents/"+agent)
        if a.get("status") in {"idle","active","running"} and a.get("lifecycleState","ready")=="ready":return
        if a.get("status") in {"terminated","pending_approval"}:raise RuntimeError("Agente indisponível")
        time.sleep(2)
    raise RuntimeError("Agente não ficou pronto")
def await_run(issue,agent,company,folder,role):
    for _ in range(120):
        runs=api("/api/issues/"+issue+"/runs")
        if isinstance(runs,dict):runs=runs.get("items",runs.get("runs",[]))
        runs=[r for r in runs if r.get("agentId")==agent]
        for r in runs:
            status=r.get("status")
            if status in {"failed","timed_out","cancelled","error"}:raise RuntimeError("Heartbeat falhou: "+str(status))
            if status in {"succeeded","success","completed"}:
                ident=r.get("runId",r.get("id"))
                if not ident:raise RuntimeError("Run sem ID")
                f=folder/(role+".json")
                if not f.exists():raise RuntimeError("Run concluído sem artefato")
                out=read(f)
                if out["identidade"]!={"agent":agent,"run":ident,"company":company}:raise RuntimeError("Proveniência divergente")
                return {"run_id":ident,"status":status,"artifact":out,"adapter":r.get("adapterType")}
        time.sleep(2)
    raise RuntimeError("Heartbeat não concluído no prazo")

def run(folder,mode="baseline"):
    if mode not in {"baseline","llm"}:raise ValueError("Modo inválido")
    folder.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(ROOT/"laboratorios/paperclip-13/demandas.json",folder/"demandas.json")
    digest=hashlib.sha256((folder/"demandas.json").read_bytes()).hexdigest()
    wait_ready()
    if api("/api/companies"):raise RuntimeError("Instância deve estar vazia e descartável")
    c=api("/api/companies","POST",{"name":"Agente.IA Alfa Sintetico","description":"Laboratório descartável sem dados reais"})
    cid=c["id"]; uuid.UUID(cid); prefix="/api/companies/"+cid
    print("Organização criada",cid,flush=True)
    evidence={"schema":1,"runtime":"paperclip-process","modo":"real_deterministico_sem_llm" if mode=="baseline" else "real_hibrido_triagem_llm","empresa":cid,"agentes":[],"execucoes":[],"entrada_sha256":digest,"aprovacao_humana":"pendente","publicado":False}
    save(folder/"evidencia.json",evidence)
    agents={}
    for role in ROLES:
        a=api(prefix+"/agents","POST",{"name":role,"role":"ceo" if role=="coordenador" else "general",
            "title":role,"reportsTo":agents.get("coordenador"),"adapterType":"process",
            "adapterConfig":{"command":sys.executable,"args":[str(Path(__file__).with_name("paperclip_worker.py").resolve()),"--role",role,"--work",str(folder.resolve()),"--mode",mode],"cwd":str(folder.resolve()),"timeoutSec":210 if role=="triagem" and mode=="llm" else 90,"graceSec":10},
            "runtimeConfig":{"heartbeat":{"enabled":True,"intervalSec":86400,"wakeOnAssignment":True,"wakeOnDemand":True}},"budgetMonthlyCents":0})
        uuid.UUID(a["id"])
        agents[role]=a["id"]
        print("Agente criado",role,a["id"],flush=True)
        evidence["agentes"].append({"papel":role,"id":a["id"]})
        save(folder/"evidencia.json",evidence)
        await_agent(a["id"])
    parent=None
    for role in ROLES:
        payload={"title":"Alfa / "+role,"description":"Executar somente a etapa sintética "+role+"; sem aprovação ou envio externo.","status":"todo","assigneeAgentId":agents[role]}
        if parent:payload["parentId"]=parent
        issue=api(prefix+"/issues","POST",payload)
        iid=issue["id"]; uuid.UUID(iid)
        print("Issue criada",role,iid,flush=True)
        if parent is None:parent=iid
        result=await_run(iid,agents[role],cid,folder,role)
        print("Heartbeat concluído",role,result["run_id"],flush=True)
        if result["artifact"]["identidade"]["company"]!=cid or result["artifact"]["entrada_sha256"]!=digest:
            raise RuntimeError("Proveniência ou entrada divergente")
        if result["artifact"]["papel"]!=role:raise RuntimeError("Papel divergente")
        # Somente o avaliador registra conclusão da etapa, nunca aprovação da entrega.
        api("/api/issues/"+iid,"PATCH",{"status":"in_review" if role=="revisor" else "done"})
        evidence["execucoes"].append({"papel":role,"issue_id":iid,**result})
        save(folder/"evidencia.json",evidence)
    api("/api/issues/"+parent,"PATCH",{"status":"in_review"})
    expected=[{"id":"D01","destino":"TI"},{"id":"D02","destino":"SECRETARIA"},{"id":"D03","destino":"REVISAR"},{"id":"D04","destino":"DUPLICADA"},{"id":"D05","destino":"REVISAR"}]
    triage=read(folder/"triagem.json")
    evidence["triagem_correta"]=triage["resultado"]==expected
    evidence["classificacoes_corretas"]=sum(a==b for a,b in zip(triage["resultado"],expected))
    evidence["total_demandas"]=len(expected)
    evidence["inferencia_triagem"]=triage.get("inferencia")
    evidence["modo_validado"]=((triage["modo"]=="deterministico_sem_llm" and mode=="baseline" and evidence["inferencia_triagem"] is None) or (mode=="llm" and triage["modo"]=="llm_real_ollama" and bool(evidence["inferencia_triagem"]) and evidence["inferencia_triagem"]["modelo"]=="qwen3.5:4b" and evidence["inferencia_triagem"]["done"] is True and evidence["inferencia_triagem"]["tokens_saida"]>0))
    evidence["revisao"]=read(folder/"revisor.json")["resultado"]
    evidence["estado_issue_pai"]=api("/api/issues/"+parent)["status"]
    evidence["entrada_preservada"]=hashlib.sha256((folder/"demandas.json").read_bytes()).hexdigest()==digest
    evidence["sucesso"]=all([len(evidence["execucoes"])==4,evidence["triagem_correta"],evidence["modo_validado"],evidence["revisao"]=={"parecer":"APROVAVEL","publicar":False,"decisao":"humana_pendente"},evidence["entrada_preservada"],evidence["estado_issue_pai"]=="in_review"])
    save(folder/"evidencia.json",evidence)
    print(json.dumps(evidence,ensure_ascii=False))
    return evidence["sucesso"]
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--instancia-descartavel",action="store_true",required=True)
    p.add_argument("--mode",choices=["baseline","llm"],default="baseline")
    a=p.parse_args()
    raise SystemExit(0 if run(a.work,a.mode) else 1)

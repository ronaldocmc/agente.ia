"""E08: sonda Paperclip real; atribuições fixadas pelo avaliador, não delegação autônoma."""
import argparse
import json
import shutil
import sys
import time
import uuid
from pathlib import Path

HERE=Path(__file__).resolve().parent
# O módulo do laboratório geral importa seu próprio worker homônimo.
sys.path.insert(0,str(HERE.parents[2]/"experimentos/v12"))
from paperclip_probe import api,await_agent,await_run,wait_ready
sys.path.pop(0)
# Evitar colisão de nomes com o worker do laboratório geral.
import importlib.util
spec=importlib.util.spec_from_file_location("diva_e08_worker",HERE/"paperclip_worker.py")
worker=importlib.util.module_from_spec(spec)
spec.loader.exec_module(worker)

EXPECTED={"agenda":["R01"],"tarefas":["R03"],"notas":["R04"],"despesas":["R05","R06"],"total_cents":28200,"decisao":"humana_pendente","enviado":False}
def run(mode,folder):
    folder=folder.resolve()
    folder.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(HERE/"PAPERCLIP_CENARIO_V1.json",folder/"cenario.json")
    sha=worker.digest(folder)
    evidence={"schema":1,"condicao":mode,"runtime":"paperclip-process","inferencia":"ausente","atribuicao":"avaliador","entrada_sha256":sha,"execucoes":[],"sucesso":False}
    worker.save(folder/"evidencia.json",evidence)
    wait_ready()
    if api("/api/companies"):raise RuntimeError("Instância deve estar vazia e descartável")
    company=api("/api/companies","POST",{"name":"DIVA E08 "+mode,"description":"Laboratório sintético descartável"})
    cid=company["id"];uuid.UUID(cid);prefix="/api/companies/"+cid
    roles=("unico",) if mode=="unico" else ("revisor",*worker.SPECIALISTS)
    agents={}
    for i,role in enumerate(roles):
        a=api(prefix+"/agents","POST",{"name":role,"role":"ceo" if i==0 else "general","title":role,"reportsTo":agents.get("revisor"),"adapterType":"process",
            "adapterConfig":{"command":sys.executable,"args":[str(HERE/"paperclip_worker.py"),"--role",role,"--work",str(folder)],"cwd":str(folder),"timeoutSec":90,"graceSec":10},
            "runtimeConfig":{"heartbeat":{"enabled":True,"intervalSec":86400,"wakeOnAssignment":True,"wakeOnDemand":True}},"budgetMonthlyCents":0})
        uuid.UUID(a["id"]);agents[role]=a["id"];await_agent(a["id"])
    evidence["agentes"]=agents
    order=("unico",) if mode=="unico" else (*worker.SPECIALISTS,"revisor")
    started=time.perf_counter_ns()
    for role in order:
        issue=api(prefix+"/issues","POST",{"title":"DIVA E08 / "+role,"description":"Executar somente a etapa sintética atribuída; sem ação externa.","status":"todo","assigneeAgentId":agents[role]})
        iid=issue["id"];uuid.UUID(iid)
        result=await_run(iid,agents[role],cid,folder,role)
        art=result["artifact"]
        if art["papel"]!=role or art["entrada_sha256"]!=sha or art["modo"]!="deterministico_sem_llm":raise RuntimeError("Proveniência divergente")
        state="in_review" if role==order[-1] else "done"
        api("/api/issues/"+iid,"PATCH",{"status":state})
        actual=api("/api/issues/"+iid)["status"]
        evidence["execucoes"].append({"papel":role,"issue_id":iid,"run_id":result["run_id"],"estado":actual,"atribuicao_confirmada":True})
        worker.save(folder/"evidencia.json",evidence)
    final=worker.read(folder/(order[-1]+".json"))["resultado"]
    evidence.update(resultado=final,latencia_ns=time.perf_counter_ns()-started,entrada_preservada=worker.digest(folder)==sha,aprovacao_humana="pendente",enviado=False)
    evidence["sucesso"]=final==EXPECTED and evidence["entrada_preservada"] and len(evidence["execucoes"])==len(order) and len({r["run_id"] for r in evidence["execucoes"]})==len(order) and all(r["estado"]==("in_review" if i==len(order)-1 else "done") for i,r in enumerate(evidence["execucoes"]))
    worker.save(folder/"evidencia.json",evidence)
    print(json.dumps(evidence,ensure_ascii=False))
    return evidence["sucesso"]
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--modo",choices=["unico","equipe"],required=True)
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--instancia-descartavel",action="store_true",required=True)
    a=p.parse_args()
    raise SystemExit(0 if run(a.modo,a.work) else 1)

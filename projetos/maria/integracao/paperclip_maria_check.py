"""Disposable Paperclip real process lab; operator-mediated delegation."""
import argparse
import hashlib
import json
import sys
import time
import uuid
from pathlib import Path
from contextlib import closing
from bridge import query
from core import connect,propose,decide
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"experimentos/v12"))
from paperclip_probe import api,await_agent,wait_ready

def wait_run(issue,agent,company,role,folder):
    for _ in range(120):
        rows=api("/api/issues/"+issue+"/runs")
        if isinstance(rows,dict):rows=rows.get("items",rows.get("runs",[]))
        for row in rows:
            if row.get("agentId")!=agent or row.get("status") not in {"succeeded","success","completed"}:continue
            run=row.get("runId",row.get("id"));uuid.UUID(run)
            path=folder/(role+"-"+run+".json")
            if path.is_file():
                obj=json.loads(path.read_text())
                if obj["identity"]=={"agent":agent,"run":run,"company":company} and obj["role"]==role:return obj
        time.sleep(1)
    raise RuntimeError("Heartbeat sem recibo correspondente")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--instancia-descartavel",action="store_true",required=True)
    a=p.parse_args();folder=a.work.resolve();folder.mkdir(parents=True,exist_ok=False)
    db=folder/"core.db"
    with closing(connect(db)) as c:
        x=propose(c,{"kind":"task","title":"MARIA-PAPERCLIP-7F91","due":None});decide(c,x["id"],True)
    before=hashlib.sha256(db.read_bytes()).hexdigest()
    wait_ready()
    if api("/api/companies"):raise RuntimeError("Instância não vazia")
    company=api("/api/companies","POST",{"name":"Mar.IA laboratório","description":"Somente dados sintéticos"})["id"];uuid.UUID(company)
    prefix="/api/companies/"+company
    agents={}
    for role in ("coordinator","agenda"):
        agent=api(prefix+"/agents","POST",{"name":"Mar.IA "+role,"role":"ceo" if role=="coordinator" else "general","title":role,"reportsTo":agents.get("coordinator"),"adapterType":"process","adapterConfig":{"command":sys.executable,"args":[str(HERE/"paperclip_maria_worker.py"),"--role",role,"--work",str(folder)],"cwd":str(folder),"timeoutSec":90,"graceSec":10},"runtimeConfig":{"heartbeat":{"enabled":True,"intervalSec":86400,"wakeOnAssignment":True,"wakeOnDemand":True}},"budgetMonthlyCents":0})
        agents[role]=agent["id"];uuid.UUID(agent["id"]);await_agent(agent["id"])
    (folder/"scope.json").write_text(json.dumps({"company":company,"agents":agents,"task":uuid.uuid4().hex}))
    evidence={"company":company,"agents":agents,"runs":[],"delegation":"operator-mediated","llm":False}
    parent=None
    for role in ("coordinator","agenda"):
        payload={"title":"Mar.IA / "+role,"description":"Etapa sintética sem escrita externa","status":"todo","assigneeAgentId":agents[role]}
        if parent:payload["parentId"]=parent
        issue=api(prefix+"/issues","POST",payload)["id"];uuid.UUID(issue)
        if parent is None:parent=issue
        art=wait_run(issue,agents[role],company,role,folder)
        if role=="coordinator":
            assert art["result"]=={"delegate":"agenda","request":{"op":"day","date":"2026-12-05"}}
        else:
            assert art["result"]["result"]==query(db,{"op":"day","date":"2026-12-05"})
        api("/api/issues/"+issue,"PATCH",{"status":"done"})
        assert api("/api/issues/"+issue)["status"]=="done"
        evidence["runs"].append({"issue":issue,**art})
    evidence["db_unchanged"]=hashlib.sha256(db.read_bytes()).hexdigest()==before
    assert evidence["db_unchanged"]
    assert len({r["identity"]["run"] for r in evidence["runs"]})==2
    evidence["gate"]=True
    (folder/"evidence.json").write_text(json.dumps(evidence,ensure_ascii=False,indent=2))
    print(json.dumps(evidence,ensure_ascii=False))
if __name__=="__main__":main()

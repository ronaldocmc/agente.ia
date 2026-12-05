"""Disposable Paperclip real process lab; operator-mediated delegation."""
import argparse
import hashlib
import json
import sys
import time
import uuid
import subprocess
import re
from pathlib import Path
from contextlib import closing
from bridge import query
from specialists import REQUESTS
from core import connect,propose,decide
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"experimentos/v12"))
from paperclip_probe import api,await_agent,wait_ready

def wait_run(issue,agent,company,role,folder):
    for _ in range(420):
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
    p.add_argument("--hermes",action="store_true")
    p.add_argument("--specialists",action="store_true")
    a=p.parse_args()
    if a.hermes and a.specialists:p.error("Modos mutuamente exclusivos")
    roles=("coordinator",*REQUESTS) if a.specialists else ("coordinator","agenda")
    folder=a.work.resolve();folder.mkdir(parents=True,exist_ok=False)
    db=folder/"core.db"
    with closing(connect(db)) as c:
        x=propose(c,{"kind":"task","title":"MARIA-PAPERCLIP-7F91","due":None});decide(c,x["id"],True)
        if a.specialists:
            for kind,title,due in [("memory","MARIA-MEM",None),("appointment","MARIA-AGENDA","2026-12-05T10:00:00+00:00"),("reminder","MARIA-ROTINA","2026-12-05T09:00:00+00:00")]:
                x=propose(c,dict(kind=kind,title=title,due=due));decide(c,x["id"],True)
    before=hashlib.sha256(db.read_bytes()).hexdigest()
    if a.hermes:subprocess.run(["bash",str(HERE/"combined_setup.sh"),str(folder)],timeout=600,check=True)
    wait_ready()
    if api("/api/companies"):raise RuntimeError("Instância não vazia")
    company=api("/api/companies","POST",{"name":"Mar.IA laboratório","description":"Somente dados sintéticos"})["id"];uuid.UUID(company)
    prefix="/api/companies/"+company
    agents={}
    for role in roles:
        agent=api(prefix+"/agents","POST",{"name":"Mar.IA "+role,"role":"ceo" if role=="coordinator" else "general","title":role,"reportsTo":agents.get("coordinator"),"adapterType":"process","adapterConfig":{"command":sys.executable,"args":[str(HERE/"paperclip_maria_worker.py"),"--role",role,"--work",str(folder)],"cwd":str(folder),"timeoutSec":360 if a.hermes else 90,"graceSec":10},"runtimeConfig":{"heartbeat":{"enabled":True,"intervalSec":86400,"wakeOnAssignment":True,"wakeOnDemand":True}},"budgetMonthlyCents":0})
        agents[role]=agent["id"];uuid.UUID(agent["id"]);await_agent(agent["id"])
    (folder/"scope.json").write_text(json.dumps({"company":company,"agents":agents,"task":uuid.uuid4().hex,"hermes":a.hermes,"specialists":a.specialists}))
    evidence={"company":company,"agents":agents,"runs":[],"delegation":"operator-mediated","llm":a.hermes}
    parent=None
    for role in roles:
        payload={"title":"Mar.IA / "+role,"description":"Etapa sintética sem escrita externa","status":"todo","assigneeAgentId":agents[role]}
        if parent:payload["parentId"]=parent
        issue=api(prefix+"/issues","POST",payload)["id"];uuid.UUID(issue)
        if parent is None:parent=issue
        art=wait_run(issue,agents[role],company,role,folder)
        if role=="coordinator":
            expected={"delegate":list(REQUESTS),"requests":REQUESTS} if a.specialists else {"delegate":"agenda","request":{"op":"day","date":"2026-12-05"}}
            assert art["result"]==expected
        elif a.specialists:
            key,title={"agenda":("appointments","MARIA-AGENDA"),"tasks":("tasks","MARIA-PAPERCLIP-7F91"),"memory":("memories","MARIA-MEM"),"routines":("reminders","MARIA-ROTINA")}[role]
            assert art["result"]["role"]==role and set(art["result"]["data"])=={key}
            assert [x["title"] for x in art["result"]["data"][key]]==[title]
        elif a.hermes:
            assert art["result"]["runtime"]=="hermes" and "MARIA-PAPERCLIP-7F91" in art["result"]["answer"]
            assert [json.loads(x) for x in (folder/"receipts/calls.jsonl").read_text().splitlines()]==[{"op":"day","date":"2026-12-05"}]
            logs=subprocess.run(["docker","logs","maria-ollama"],capture_output=True,text=True,check=True).stdout+subprocess.run(["docker","logs","maria-ollama"],capture_output=True,text=True,check=True).stderr
            assert re.search(r"200.*POST.*(/api/chat|/api/generate|/v1/chat/completions)",logs)
            evidence["tool_observed"]=True
            evidence["inference_observed"]=True
        else:
            assert art["result"]["result"]==query(db,{"op":"day","date":"2026-12-05"})
        api("/api/issues/"+issue,"PATCH",{"status":"done"})
        assert api("/api/issues/"+issue)["status"]=="done"
        evidence["runs"].append({"issue":issue,**art})
    evidence["db_unchanged"]=hashlib.sha256(db.read_bytes()).hexdigest()==before
    assert evidence["db_unchanged"]
    assert len({r["identity"]["run"] for r in evidence["runs"]})==len(roles)
    evidence["gate"]=True
    (folder/"evidence.json").write_text(json.dumps(evidence,ensure_ascii=False,indent=2))
    print(json.dumps(evidence,ensure_ascii=False))
if __name__=="__main__":main()

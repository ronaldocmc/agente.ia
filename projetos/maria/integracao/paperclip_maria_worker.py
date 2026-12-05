"""Trusted Process Adapter lab: fixed role and read-only query."""
import argparse
import json
import os
import uuid
import subprocess
from pathlib import Path
from worker import execute
from specialists import specialist,REQUESTS

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--role",choices=["coordinator",*REQUESTS],required=True)
    p.add_argument("--work",type=Path,required=True)
    a=p.parse_args()
    identity={k:os.environ["PAPERCLIP_"+k.upper()+"_ID"] for k in ("agent","run","company")}
    for value in identity.values():uuid.UUID(value)
    scope=json.loads((a.work/"scope.json").read_text())
    if identity["company"]!=scope["company"] or identity["agent"]!=scope["agents"][a.role]:raise ValueError("Identidade divergente")
    if a.role=="coordinator":
        result={"delegate":list(REQUESTS),"requests":REQUESTS} if scope.get("specialists") else {"delegate":"agenda","request":{"op":"day","date":"2026-12-05"}}
    elif scope.get("specialists") is True:
        result=specialist(a.work/"core.db",a.work/"ledger.db",scope["task"],a.role)
    elif scope.get("hermes") is True:
        r=subprocess.run(["bash",str(Path(__file__).with_name("combined_run.sh")),str(a.work)],capture_output=True,text=True,timeout=330,check=True)
        lines=r.stdout.splitlines()
        ends=[i for i,x in enumerate(lines) if x.strip()=="☤ Hermes"]
        if not ends:raise ValueError("Resposta final ausente")
        answer=[]
        for line in lines[ends[-1]+1:]:
            if line.strip().startswith(("─","Resume this session")):break
            answer.append(line)
        result={"runtime":"hermes","answer":"\n".join(answer).strip()}
    else:
        result=execute(a.work/"core.db",a.work/"ledger.db",{"task_id":scope["task"],"agent":"agenda","request":{"op":"day","date":"2026-12-05"}})
    artifact={"role":a.role,"identity":identity,"result":result}
    with (a.work/(a.role+"-"+identity["run"]+".json")).open("x") as f:json.dump(artifact,f)
if __name__=="__main__":main()

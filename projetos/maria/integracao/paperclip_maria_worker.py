"""Trusted Process Adapter lab: fixed role and read-only query."""
import argparse
import json
import os
import uuid
from pathlib import Path
from worker import execute

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--role",choices=["coordinator","agenda"],required=True)
    p.add_argument("--work",type=Path,required=True)
    a=p.parse_args()
    identity={k:os.environ["PAPERCLIP_"+k.upper()+"_ID"] for k in ("agent","run","company")}
    for value in identity.values():uuid.UUID(value)
    scope=json.loads((a.work/"scope.json").read_text())
    if identity["company"]!=scope["company"] or identity["agent"]!=scope["agents"][a.role]:raise ValueError("Identidade divergente")
    if a.role=="coordinator":
        result={"delegate":"agenda","request":{"op":"day","date":"2026-12-05"}}
    else:
        result=execute(a.work/"core.db",a.work/"ledger.db",{"task_id":scope["task"],"agent":"agenda","request":{"op":"day","date":"2026-12-05"}})
    artifact={"role":a.role,"identity":identity,"result":result}
    with (a.work/(a.role+"-"+identity["run"]+".json")).open("x") as f:json.dump(artifact,f)
if __name__=="__main__":main()

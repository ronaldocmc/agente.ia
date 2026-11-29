"""Simulações didáticas locais; não são uma API Paperclip."""
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def run(n,d):
    if n==1: return {"local_only":d["environment"]=="local" and not d["public"]}
    if n==2: return {"valid":all(d.get(k) for k in ("company","goal","agent"))}
    if n==3: return {"valid":len(set(d["roles"]))==4 and d["approver"] not in d["roles"]}
    if n==4:
        order=[]; remaining=list(d["tasks"])
        while remaining:
            ready=[t for t in remaining if set(t["depends"])<=set(order)]
            if not ready: raise ValueError("dependência inválida ou ciclo")
            for t in ready: order.append(t["id"]); remaining.remove(t)
        return {"order":order}
    if n==5: return {"unique":list(dict.fromkeys(d["events"]))}
    if n in (6,11):
        tasks=d["tasks"] if n==6 else d["requests"]
        return {"statuses":["timeout" if t.get("timeout") else "ok" if t.get("task_id") and t.get("payload") else "invalid" for t in tasks]}
    if n==7: return {"destinos":[{"tecnologia":"TI","documento":"SECRETARIA"}.get(t["categoria"],"REVISAR") for t in d["demandas"]]}
    if n==8:
        latest={}
        for x in d["documents"]:
            if x["allowed"] and (x["id"] not in latest or x["version"]>latest[x["id"]]["version"]): latest[x["id"]]=x
        return {"visible":[x["text"] for x in latest.values()]}
    if n==9:
        spent=0; accepted=[]
        for cost in d["costs"]:
            ok=cost>=0 and spent+cost<=d["limit"]; accepted.append(ok)
            if ok: spent+=cost
        return {"accepted":accepted,"spent":spent}
    if n==10: return {"allowed":[x["role"]=="executor" and x["approved"] is True for x in d["requests"]]}
    if n==12: return {"unique":list(dict.fromkeys(d["events"])),"published":False}
    raise ValueError(n)
def test(n):
    p=ROOT/f"lab{n:02d}"
    load=lambda name:json.loads((p/name).read_text(encoding="utf-8"))
    result=run(n,load("fixture.json"))
    assert result==load("expected.json"),(n,result)
    print(json.dumps({"lab":n,"result":result},ensure_ascii=False))
if __name__=="__main__":
    for n in (range(1,13) if sys.argv[1:]==["--all"] else [int(sys.argv[1])]): test(n)

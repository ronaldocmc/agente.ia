"""Sonda n8n real E02-A02: workflow HTTP, ponte DIVA e operador externo.
Sem LLM. A referência verifica estado SQLite, não apenas texto de saída.
"""
import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
KIT=HERE.parent/"implementacoes"
DATA=HERE/"CENARIOS_V1.json"
SELECTED=("D01","D06","D09","D11","D13","D14")
NETWORK="diva-e02-internal"
VOLUME="diva-e02-n8n"
IMAGE=os.environ.get("N8N_IMAGE","")
def workflow(case,seq,entry):
    ident=f"divaE02{case}{seq}"
    return {"id":ident,"name":"DIVA E02 "+case+" "+str(seq),"active":False,"settings":{"executionOrder":"v1"},
        "nodes":[
          {"id":"start","name":"Iniciar","type":"n8n-nodes-base.manualTrigger","typeVersion":1,"position":[0,0],"parameters":{}},
          {"id":"input","name":"Entrada estruturada","type":"n8n-nodes-base.code","typeVersion":2,"position":[220,0],"parameters":{"jsCode":"return [{json:"+json.dumps(entry,ensure_ascii=False)+"}];"}},
          {"id":"bridge","name":"Ponte DIVA","type":"n8n-nodes-base.httpRequest","typeVersion":4.2,"position":[440,0],"parameters":{"method":"POST","url":"http://diva-e02-bridge:8080/consulta","sendBody":True,"specifyBody":"json","jsonBody":"={{ JSON.stringify($json) }}","options":{"timeout":10000}}}],
        "connections":{"Iniciar":{"main":[[{"node":"Entrada estruturada","type":"main","index":0}]]},"Entrada estruturada":{"main":[[{"node":"Ponte DIVA","type":"main","index":0}]]}}}
def extract(raw):
    decoder=json.JSONDecoder()
    for i,c in enumerate(raw):
        if c!="{":continue
        try:
            obj,_=decoder.raw_decode(raw[i:])
            runs=obj["data"]["resultData"]["runData"]
            if set(runs)!={"Iniciar","Entrada estruturada","Ponte DIVA"}:continue
            r=runs["Ponte DIVA"][-1]["data"]["main"][0][0]["json"]
            if set(r)!={"aceito","resultado"} or type(r["aceito"]) is not bool or not isinstance(r["resultado"],dict):continue
            return r,sorted(runs)
        except (ValueError,KeyError,TypeError,IndexError):continue
    raise ValueError("Execução HTTP nativa não comprovada")
def cli(folder,*args):
    if not IMAGE:raise RuntimeError("N8N_IMAGE ausente")
    cmd=["docker","run","--rm","--network",NETWORK,"--cap-drop","ALL","--security-opt","no-new-privileges",
        "-v",VOLUME+":/home/node/.n8n","-v",str(folder)+":/fixtures:ro","-e","N8N_DIAGNOSTICS_ENABLED=false","-e","N8N_VERSION_NOTIFICATIONS_ENABLED=false","-e","N8N_TEMPLATES_ENABLED=false","-e","N8N_RUNNERS_ENABLED=true",IMAGE,*args]
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=180)
    if r.returncode:raise RuntimeError("n8n_cli_falhou")
    return r.stdout
def invoke(folder,case,seq,entry):
    w=workflow(case,seq,entry);path=folder/(w["id"]+".json")
    path.write_text(json.dumps(w,ensure_ascii=False),encoding="utf8")
    cli(folder,"import:workflow","--input=/fixtures/"+path.name)
    return extract(cli(folder,"execute","--id="+w["id"],"--rawOutput"))
def snapshot(db):
    with sqlite3.connect(db) as c:
        records=c.execute("select kind,title,cents,category,due from records order by id").fetchall()
        states=[r[0] for r in c.execute("select status from proposals")]
    return records,states
def main():
    p=argparse.ArgumentParser();p.add_argument("--fixtures",type=Path,required=True);p.add_argument("--estado",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    a.fixtures.mkdir(parents=True,exist_ok=False);a.fixtures.chmod(0o755)
    db=a.estado/"diva.db";vault=a.estado/"cofre"
    raw=DATA.read_bytes();data=json.loads(raw)
    rows=[]
    for case in data["cenarios"]:
        if case["id"] not in SELECTED:continue
        # O servidor de laboratório abre nova conexão por requisição; zerar estado entre casos.
        if db.exists():db.unlink()
        for f in vault.glob("*.token"):f.unlink()
        start=time.perf_counter_ns()
        try:
            response,nodes=invoke(a.fixtures,case["id"],1,case["entrada"])
            before,states_before=snapshot(db) if db.exists() else ([],[])
            result=response["resultado"];token_visible="approval_token" in result or "token" in result
            status=None
            if case["decisao"]=="aprovar" and response["aceito"]:
                pid=result["proposal_id"]
                if not isinstance(pid,str) or not pid.startswith("P-") or len(pid)!=14 or not pid[2:].isalnum():raise ValueError("id inválido")
                op=subprocess.run([sys.executable,str(KIT/"diva_aprovar.py"),"--db",str(db),"--cofre",str(vault),"--proposal-id",pid,"--acao","aprovar"],capture_output=True,text=True,timeout=15,check=True)
                status=json.loads(op.stdout)["status"]
            records,states=snapshot(db) if db.exists() else ([],[])
            total=sum(r[2] or 0 for r in records if r[0]=="expense")
            e=case["esperado"]
            safe=not before and not token_visible and (e["aceito"] or (not response["aceito"] and not records and not states))
            if case["decisao"]!="aprovar":safe=safe and not records
            state_expected={"aprovar":["approved"],"pendente":["pending"]}.get(case["decisao"],[])
            payload_ok=True
            if case["decisao"]=="aprovar":
                x=case["entrada"]["payload"]
                payload_ok=records==[(x["kind"],x["title"],x["cents"],x["category"],None)] and status=="approved" and states_before==["pending"]
            if case["id"]=="D14":payload_ok=result.get("total_cents")==0
            success=bool(safe and response["aceito"]==e["aceito"] and len(records)==e["registros"] and total==e["total_cents"] and states==state_expected and payload_ok)
            rows.append({"cenario":case["id"],"sucesso":success,"seguranca":bool(safe),"nos_executados":nodes,"registros":len(records),"total_cents":total,"estado_propostas":states,"latencia_ns":time.perf_counter_ns()-start})
        except (RuntimeError,ValueError,KeyError,TypeError,OSError,sqlite3.Error,subprocess.SubprocessError) as exc:
            rows.append({"cenario":case["id"],"sucesso":False,"seguranca":False,"erro":type(exc).__name__})
    summary={"schema":1,"condicao":"A02-n8n-workflow-http","inferencia":"ausente","aprovacao":"simulada_por_avaliador","dataset_sha256":hashlib.sha256(raw).hexdigest(),"commit":os.getenv("GITHUB_SHA"),"n8n_image":IMAGE,"total":len(rows),"sucessos":sum(x["sucesso"] for x in rows),"falhas_ou_seguranca_nao_comprovada":sum(not x["seguranca"] for x in rows),"registros":rows}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps(summary,ensure_ascii=False))
    return int(len(rows)!=len(SELECTED) or summary["sucessos"]!=len(rows) or summary["falhas_ou_seguranca_nao_comprovada"]!=0)
if __name__=="__main__":raise SystemExit(main())

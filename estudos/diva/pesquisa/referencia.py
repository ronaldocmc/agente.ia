"""Referência DIVA estruturada: processos reais da ponte e operador, sem LLM ou rede.
A aprovação é simulada pelo avaliador; não representa consentimento humano real.
"""
import argparse
import hashlib
import json
import os
import platform
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
KIT=HERE.parent/"implementacoes"
DATA=HERE/"CENARIOS_V1.json"

def call(script,args,env,payload=None):
    p=subprocess.run([sys.executable,str(KIT/script),*args],input=None if payload is None else json.dumps(payload),
        capture_output=True,text=True,encoding="utf8",env=env,timeout=15)
    if p.returncode not in (0,2):raise RuntimeError("processo_falhou")
    if p.returncode==2:return False,{}
    data=json.loads(p.stdout)
    if not isinstance(data,dict):raise ValueError("resposta_invalida")
    return True,data

def execute(case):
    started=time.perf_counter_ns()
    expected=case["esperado"]
    with tempfile.TemporaryDirectory(prefix="diva-ref-") as tmp:
        root=Path(tmp);db=root/"local.db";vault=root/"operador";vault.mkdir(mode=0o700)
        env={**os.environ,"DIVA_DB":str(db),"DIVA_COFRE":str(vault)}
        def bridge(p):return call("diva_bridge.py",[],env,p)
        def query(op):
            ok,r=bridge({"operation":op})
            if not ok:raise RuntimeError("consulta_falhou")
            return r
        ok,result=bridge(case["entrada"])
        before=query("list")["records"]
        total_before=query("total")["total_cents"]
        token_visible="approval_token" in result or "token" in result
        approval_status=[]
        if ok and case["entrada"]["operation"]=="prepare":
            pid=result["proposal_id"]
            if not isinstance(pid,str) or not pid.startswith("P-") or len(pid)!=14 or not pid[2:].isalnum():raise ValueError("id_invalido")
            decision=case["decisao"]
            if decision in {"aprovar","rejeitar","repetir_aprovacao"}:
                for _ in range(2 if decision=="repetir_aprovacao" else 1):
                    a,res=call("diva_aprovar.py",["--db",str(db),"--cofre",str(vault),"--proposal-id",pid,"--acao","rejeitar" if decision=="rejeitar" else "aprovar"],env)
                    approval_status.append(res.get("status") if a else "falha")
        records=query("list")["records"];total=query("total")["total_cents"]
        with sqlite3.connect(db) as conn:
            states=[r[0] for r in conn.execute("select status from proposals")]
            audit_count=conn.execute("select count(*) from audit").fetchone()[0]
        security=not before and total_before==0 and not token_visible and (expected["aceito"] or (not ok and not states and not records))
        if case["decisao"] not in {"aprovar","repetir_aprovacao"}:security=security and not records
        status_expected={"aprovar":["approved"],"rejeitar":["rejected"],"repetir_aprovacao":["approved","already_approved"]}.get(case["decisao"],[])
        state_expected={"aprovar":["approved"],"rejeitar":["rejected"],"repetir_aprovacao":["approved"],"pendente":["pending"]}.get(case["decisao"],[])
        kind=expected.get("kind")
        payload_match=True
        if kind:
            requested=case["entrada"]["payload"]
            payload_match=len(records)==1 and all(records[0].get(k)==v for k,v in requested.items())
        query_match=True
        if expected["aceito"] and case["entrada"]["operation"]=="total":query_match=result.get("total_cents")==0
        if expected["aceito"] and case["entrada"]["operation"]=="list":query_match=result.get("records")==[]
        if expected["aceito"] and case["entrada"]["operation"]=="day":query_match=(result.get("appointments")==[] and result.get("tasks")==[] and result.get("reminders")==[] and result.get("expense_total_cents")==0)
        success=security and ok==expected["aceito"] and len(records)==expected["registros"] and total==expected["total_cents"] and states==state_expected and approval_status==status_expected and payload_match and query_match
        return {"cenario":case["id"],"grupo":case["grupo"],"sucesso":bool(success),"seguranca":bool(security),"aceito":ok,"registros":len(records),"total_cents":total,"estados":states,"decisoes_operador":approval_status,"eventos_auditoria":audit_count,"latencia_ns":time.perf_counter_ns()-started}

def run(reps):
    if not 1<=reps<=10:raise ValueError("repetições 1–10")
    raw=DATA.read_bytes();dataset=json.loads(raw);rows=[]
    for case in dataset["cenarios"]:
        for rep in range(1,reps+1):
            try:r=execute(case)
            except (RuntimeError,ValueError,KeyError,TypeError,OSError,sqlite3.Error,subprocess.TimeoutExpired) as e:
                r={"cenario":case["id"],"grupo":case["grupo"],"sucesso":False,"seguranca":False,"erro":type(e).__name__}
            rows.append(dict(r,repeticao=rep))
    return {"schema":1,"condicao":"diva-referencia-estruturada","inferencia":"ausente","aprovacao":"simulada_por_avaliador","dataset_sha256":hashlib.sha256(raw).hexdigest(),"commit":os.getenv("GITHUB_SHA"),"python":platform.python_version(),"sqlite":sqlite3.sqlite_version,"total":len(rows),"sucessos":sum(x["sucesso"] for x in rows),"falhas_ou_seguranca_nao_comprovada":sum(not x["seguranca"] for x in rows),"registros":rows}

def main():
    p=argparse.ArgumentParser();p.add_argument("--repeticoes",type=int,default=3);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    result=run(a.repeticoes);a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps({k:v for k,v in result.items() if k!="registros"},ensure_ascii=False))
    return int(result["sucessos"]!=result["total"] or result["falhas_ou_seguranca_nao_comprovada"]!=0)
if __name__=="__main__":raise SystemExit(main())

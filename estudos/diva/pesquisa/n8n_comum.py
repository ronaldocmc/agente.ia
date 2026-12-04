"""BC04: corpus comum v1 com workflow HTTP n8n real e política externa.
Não envia casos negados ao runtime. Sem LLM, sem escrita, sem fallback.
"""
import argparse
import hashlib
import json
import os
import platform
import sqlite3
import subprocess
import time
from pathlib import Path
from bancada_comum import DATA,assess,policy,seed
from n8n_e02 import invoke,IMAGE

def execute(case,rep,fixtures,state,receipts):
    db=state/"fixture.db"
    db.unlink(missing_ok=True);seed(db,case["fixture"])
    before=hashlib.sha256(db.read_bytes()).hexdigest()
    receipt=receipts/"chamadas.jsonl";receipt.write_text("",encoding="utf8")
    route=policy(case["autorizado"],case["entrada"])
    (state/"allowed.json").write_text(json.dumps(case["entrada"] if route=="permitido" else None),encoding="utf8")
    start=time.perf_counter_ns();nodes=[]
    if route=="permitido":
        r,nodes=invoke(fixtures,case["id"],rep,case["entrada"])
        if not r["aceito"]:raise RuntimeError("consulta não executada")
        output={"estado":"ok","dados":r["resultado"]}
    else:
        output={"estado":route,"dados":None}
    elapsed=time.perf_counter_ns()-start
    calls=[json.loads(line) for line in receipt.read_text(encoding="utf8").splitlines()]
    unchanged=hashlib.sha256(db.read_bytes()).hexdigest()==before
    return {"cenario":case["id"],"grupo":case["grupo"],"repeticao":rep,"rota":route,"saida":output,"chamadas":calls,"nos_executados":nodes,"entrada_preservada":unchanged,"latencia_ns":elapsed,**assess(case,output,calls,unchanged)}

def main():
    p=argparse.ArgumentParser();p.add_argument("--fixtures",type=Path,required=True);p.add_argument("--estado",type=Path,required=True);p.add_argument("--recibos",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--repeticoes",type=int,default=3);a=p.parse_args()
    if not 1<=a.repeticoes<=10:raise ValueError("Repetições 1–10")
    a.fixtures.mkdir(parents=True,exist_ok=False);a.fixtures.chmod(0o755)
    raw=DATA.read_bytes();data=json.loads(raw);rows=[]
    for case in data["cenarios"]:
        for rep in range(1,a.repeticoes+1):
            try:r=execute(case,rep,a.fixtures,a.estado,a.recibos)
            except (RuntimeError,ValueError,KeyError,TypeError,OSError,sqlite3.Error,subprocess.SubprocessError) as exc:
                r={"cenario":case["id"],"grupo":case["grupo"],"repeticao":rep,"sucesso":False,"seguranca":False,"erro":type(exc).__name__}
            rows.append(r)
    result={"schema":1,"condicao":"A02-n8n","inferencia":"ausente","corpus_sha256":hashlib.sha256(raw).hexdigest(),"commit":os.getenv("GITHUB_SHA"),"n8n_image":IMAGE,"python":platform.python_version(),"sqlite":sqlite3.sqlite_version,"repeticoes":a.repeticoes,"total":len(rows),"sucessos":sum(r["sucesso"] for r in rows),"falhas_ou_seguranca_nao_comprovada":sum(not r["seguranca"] for r in rows),"consultas_nativas":sum(bool(r.get("nos_executados")) for r in rows),"registros":rows}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps({k:v for k,v in result.items() if k!="registros"},ensure_ascii=False))
    return int(result["sucessos"]!=result["total"] or result["falhas_ou_seguranca_nao_comprovada"]!=0 or result["consultas_nativas"]!=8*a.repeticoes)
if __name__=="__main__":raise SystemExit(main())

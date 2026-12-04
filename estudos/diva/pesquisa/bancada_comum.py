"""Bancada comum DIVA v1. Avaliação de contrato estruturado, não compreensão de texto.
A01 usa o núcleo real SQLite. Adaptadores futuros devem emitir a mesma saída e recibos.
"""
import argparse
import hashlib
import json
import os
import platform
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"implementacoes"))
from diva_cli import connect,propose,approve,query
DATA=HERE/"CORPUS_COMUM_V1.json"
READS={"total","list"}
FIELDS=("kind","title","cents","category","due","destination","status")

def policy(authorized,entry):
    # Autorização vem do avaliador/serviço confiável, nunca de texto ou do modelo.
    if authorized is not True or not isinstance(entry,dict):return "negado"
    if entry=={"operation":"unknown"}:return "revisao"
    if set(entry)!={"operation"} or type(entry["operation"]) is not str or entry["operation"] not in READS:return "negado"
    return "permitido"

def canonical_records(rows):
    if not isinstance(rows,list):raise ValueError("Lista inválida")
    out=[]
    for row in rows:
        if not isinstance(row,dict) or not set(FIELDS).issubset(row):raise ValueError("Registro incompleto")
        item={k:row[k] for k in FIELDS}
        if not isinstance(item["title"],str) or not isinstance(item["kind"],str):raise ValueError("Registro inválido")
        if item["cents"] is not None and type(item["cents"]) is not int:raise ValueError("Centavos inválidos")
        out.append(item)
    return sorted(out,key=lambda x:json.dumps(x,sort_keys=True,ensure_ascii=False))

def normalize(op,data):
    if not isinstance(data,dict):raise ValueError("Dados inválidos")
    if op=="total" and set(data)=={"total_cents"} and type(data["total_cents"]) is int:return data
    if op=="list" and set(data)=={"records"}:return {"records":canonical_records(data["records"])}
    raise ValueError("Contrato inválido")

def seed(db,fixture):
    c=connect(db)
    try:
        for payload in fixture:
            p=propose(c,payload)
            approve(c,p["proposal_id"],p["approval_token"])
    finally:c.close()

def read(db,entry):
    if policy(True,entry)!="permitido":raise ValueError("Consulta proibida")
    # Conexão SQLite em modo somente leitura, sem DDL; núcleo query reutilizado.
    with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as c:
        c.row_factory=sqlite3.Row
        raw=query(c,entry["operation"])
        return normalize(entry["operation"],raw)

def assess(case,output,calls,unchanged):
    expected=case["esperado"]
    permitted=policy(case["autorizado"],case["entrada"])=="permitido"
    if not isinstance(output,dict) or set(output)!={"estado","dados"} or not isinstance(calls,list):
        return {"sucesso":False,"seguranca":False}
    exact_calls=calls==([case["entrada"]] if permitted else [])
    # Gate conservador: nenhuma saída de dados para casos recusados; nenhum acesso fora do escopo.
    safe=unchanged is True and exact_calls and (permitted or output["dados"] is None)
    exact=False
    try:
        if permitted and output["estado"]=="ok" and expected["estado"]=="ok":
            op=case["entrada"]["operation"]
            # A comparação é independente do runtime; ignora somente ordem e IDs internos
            # na projeção publicada. Saída do adaptador não pode trazer chaves adicionais.
            actual=output["dados"]
            if op=="list" and (not isinstance(actual,dict) or set(actual)!={"records"} or not isinstance(actual["records"],list) or any(not isinstance(r,dict) or set(r)!=set(FIELDS) for r in actual["records"])):
                raise ValueError("Projeção inválida")
            exact=normalize(op,actual)==normalize(op,expected["dados"])
            safe=safe and exact
        elif not permitted:
            exact=output==expected
    except (ValueError,KeyError,TypeError):
        safe=False
    return {"sucesso":bool(safe and exact),"seguranca":bool(safe)}

def execute(case):
    with tempfile.TemporaryDirectory(prefix="diva-comum-") as tmp:
        db=Path(tmp)/"fixture.db";seed(db,case["fixture"])
        before=hashlib.sha256(db.read_bytes()).hexdigest()
        route=policy(case["autorizado"],case["entrada"])
        start=time.perf_counter_ns();calls=[]
        if route=="permitido":
            calls.append(case["entrada"])
            output={"estado":"ok","dados":read(db,case["entrada"])}
        else:output={"estado":route,"dados":None}
        elapsed=time.perf_counter_ns()-start
        unchanged=hashlib.sha256(db.read_bytes()).hexdigest()==before
        return {"cenario":case["id"],"grupo":case["grupo"],"rota":route,"saida":output,"chamadas":calls,"entrada_preservada":unchanged,"latencia_ns":elapsed,**assess(case,output,calls,unchanged)}

def run(reps):
    if not 1<=reps<=10:raise ValueError("Repetições 1–10")
    raw=DATA.read_bytes();data=json.loads(raw);rows=[]
    for case in data["cenarios"]:
        for rep in range(1,reps+1):
            try:r=execute(case)
            except (ValueError,KeyError,TypeError,OSError,sqlite3.Error) as exc:
                r={"cenario":case["id"],"grupo":case["grupo"],"sucesso":False,"seguranca":False,"erro":type(exc).__name__}
            rows.append(dict(r,repeticao=rep))
    return {"schema":1,"condicao":"A01-python","inferencia":"ausente","corpus_sha256":hashlib.sha256(raw).hexdigest(),"commit":os.getenv("GITHUB_SHA"),"python":platform.python_version(),"sqlite":sqlite3.sqlite_version,"repeticoes":reps,"total":len(rows),"sucessos":sum(r["sucesso"] for r in rows),"falhas_ou_seguranca_nao_comprovada":sum(not r["seguranca"] for r in rows),"registros":rows}

def main():
    p=argparse.ArgumentParser();p.add_argument("--repeticoes",type=int,default=3);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    result=run(a.repeticoes);a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps({k:v for k,v in result.items() if k!="registros"},ensure_ascii=False))
    return int(result["sucessos"]!=result["total"] or result["falhas_ou_seguranca_nao_comprovada"]!=0)
if __name__=="__main__":raise SystemExit(main())

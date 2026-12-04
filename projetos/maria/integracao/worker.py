"""Contrato de execução para futuro adaptador Paperclip.
Idempotência por tarefa e agente, sem chamadas ao Paperclip real nesta versão.
Apenas leituras sintéticas; autorização por função é externa ao modelo.
"""
import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from bridge import query
ROLES={"coordinator":{"day","memory"},"agenda":{"day"},"tasks":{"day"},"memory":{"memory"},"routines":{"day"}}
def execute(db,ledger,job):
    if not isinstance(job,dict) or set(job)!={"task_id","agent","request"}:
        raise ValueError("Contrato inválido")
    tid,agent,req=job["task_id"],job["agent"],job["request"]
    if not isinstance(tid,str) or not 1<=len(tid)<=128 or not isinstance(agent,str) or not isinstance(req,dict) or not isinstance(req.get("op"),str) or req["op"] not in ROLES.get(agent,set()):
        raise ValueError("Tarefa não autorizada")
    if Path(db).resolve()==Path(ledger).resolve():
        raise ValueError("Banco e recibos devem ser separados")
    digest=hashlib.sha256(json.dumps(job,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    with closing(sqlite3.connect(ledger)) as c:
        c.execute("CREATE TABLE IF NOT EXISTS receipts(agent TEXT,task TEXT,digest TEXT,result TEXT,PRIMARY KEY(agent,task))")
        with c:
            c.execute("BEGIN IMMEDIATE")
            row=c.execute("SELECT digest,result FROM receipts WHERE agent=? AND task=?",(agent,tid)).fetchone()
            if row:
                if row[0]!=digest:raise ValueError("Identificador reutilizado com conteúdo diferente")
                return {"task_id":tid,"agent":agent,"replayed":True,"result":json.loads(row[1])}
            result=query(db,req)
            c.execute("INSERT INTO receipts VALUES(?,?,?,?)",(agent,tid,digest,json.dumps(result,ensure_ascii=False)))
            return {"task_id":tid,"agent":agent,"replayed":False,"result":result}

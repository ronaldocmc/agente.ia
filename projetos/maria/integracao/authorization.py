"""Local single-operator authorization gate. Not remote authentication or a vault."""
import json
import sqlite3
import uuid
from datetime import date
from contextlib import closing
from pathlib import Path
from worker import execute

ROLE_OP={"agenda":"day","tasks":"day","routines":"day","memory":"memory"}
def validate(role,request):
    if not isinstance(role,str) or role not in ROLE_OP or not isinstance(request,dict):raise ValueError("Papel inválido")
    op=ROLE_OP[role]
    key="date" if op=="day" else "query"
    if set(request)!={"op",key} or request["op"]!=op or not isinstance(request[key],str):raise ValueError("Escopo inválido")
    value=request[key]
    if op=="day":
        if date.fromisoformat(value).isoformat()!=value:raise ValueError("Data inválida")
    elif not 1<=len(value.strip())<=500:raise ValueError("Busca inválida")
    return dict(request)
def open_gate(path):
    c=sqlite3.connect(path)
    c.row_factory=sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS approvals(id TEXT PRIMARY KEY, role TEXT NOT NULL, request TEXT NOT NULL, status TEXT NOT NULL)")
    return c
def propose(c,role,request):
    validated=validate(role,request)
    ident=uuid.uuid4().hex
    with c:c.execute("INSERT INTO approvals VALUES(?,?,?,?)",(ident,role,json.dumps(validated,sort_keys=True),"pending"))
    return {"id":ident,"role":role,"request":validated,"status":"pending"}
def decide(c,ident,approved):
    if type(approved) is not bool:raise ValueError("Decisão explícita obrigatória")
    with c:
        c.execute("BEGIN IMMEDIATE")
        r=c.execute("SELECT status FROM approvals WHERE id=?",(ident,)).fetchone()
        if not r or r["status"]!="pending":raise ValueError("Proposta não pendente")
        status="approved" if approved else "rejected"
        c.execute("UPDATE approvals SET status=? WHERE id=?",(status,ident))
    return status
def dispatch(db,ledger,gate,ident):
    paths=[Path(p).resolve() for p in (db,ledger,gate)]
    if len(set(paths))!=3:raise ValueError("Bancos distintos obrigatórios")
    with closing(open_gate(gate)) as c:
        r=c.execute("SELECT * FROM approvals WHERE id=?",(ident,)).fetchone()
        if not r or r["status"]!="approved":raise ValueError("Sem aprovação")
        role=r["role"];request=validate(role,json.loads(r["request"]))
    receipt=execute(db,ledger,{"task_id":ident,"agent":role,"request":request})
    data=receipt["result"]
    key={"agenda":"appointments","tasks":"tasks","routines":"reminders","memory":"memories"}[role]
    return {"agent":role,"task_id":ident,"replayed":receipt["replayed"],"data":{key:data if role=="memory" else data[key]}}

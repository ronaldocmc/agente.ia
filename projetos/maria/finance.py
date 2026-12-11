"""Local financial ledger, synthetic data only. No bank access or payments."""
import json
import sqlite3
import uuid
from datetime import date
from contextlib import closing

def open_finance(path):
    c=sqlite3.connect(path)
    c.row_factory=sqlite3.Row
    c.executescript("""
    CREATE TABLE IF NOT EXISTS finance_proposals(id TEXT PRIMARY KEY,payload TEXT NOT NULL,status TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS finance_entries(id TEXT PRIMARY KEY,kind TEXT NOT NULL,cents INTEGER NOT NULL,category TEXT NOT NULL,description TEXT NOT NULL,day TEXT NOT NULL);
    """)
    return c

def iso(value):
    if not isinstance(value,str) or date.fromisoformat(value).isoformat()!=value:
        raise ValueError("Data inválida")
    return value

def validate(p):
    if not isinstance(p,dict) or set(p)!={"kind","cents","category","description","day"}:
        raise ValueError("Contrato inválido")
    if p["kind"] not in ("income","expense") or type(p["cents"]) is not int or not 1<=p["cents"]<=10**12:
        raise ValueError("Valor ou tipo inválido")
    for key in ("category","description"):
        if not isinstance(p[key],str) or not 1<=len(p[key].strip())<=(80 if key=="category" else 500):
            raise ValueError("Campo inválido")
    return {**p,"category":p["category"].strip(),"description":p["description"].strip(),"day":iso(p["day"])}

def prepare(c,payload):
    p=validate(payload); ident=uuid.uuid4().hex
    with c:
        c.execute("INSERT INTO finance_proposals VALUES(?,?,?)",(ident,json.dumps(p,ensure_ascii=False,sort_keys=True),"pending"))
    return {"id":ident,"status":"pending","payload":p}

def decide(c,ident,approved):
    if type(approved) is not bool:raise ValueError("Decisão explícita obrigatória")
    with c:
        c.execute("BEGIN IMMEDIATE")
        r=c.execute("SELECT * FROM finance_proposals WHERE id=?",(ident,)).fetchone()
        if not r:raise ValueError("Proposta inexistente")
        if r["status"]!="pending":return {"id":ident,"status":r["status"],"replayed":True}
        status="approved" if approved else "rejected"
        if approved:
            p=validate(json.loads(r["payload"]))
            c.execute("INSERT INTO finance_entries VALUES(?,?,?,?,?,?)",(ident,p["kind"],p["cents"],p["category"],p["description"],p["day"]))
        c.execute("UPDATE finance_proposals SET status=? WHERE id=?",(status,ident))
    return {"id":ident,"status":status,"replayed":False}

def report(c,start,end,category=None):
    if iso(start)>iso(end):raise ValueError("Período inválido")
    if category is not None and (not isinstance(category,str) or not 1<=len(category.strip())<=80):raise ValueError("Categoria inválida")
    rows=[dict(r) for r in c.execute("SELECT * FROM finance_entries WHERE day BETWEEN ? AND ? AND (? IS NULL OR category=?) ORDER BY day,id",(start,end,category,category))]
    income=sum(r["cents"] for r in rows if r["kind"]=="income")
    expense=sum(r["cents"] for r in rows if r["kind"]=="expense")
    return {"currency":"BRL","start":start,"end":end,"income_cents":income,"expense_cents":expense,"balance_cents":income-expense,"entries":rows,"source":"local_ledger","bank_balance":False}

"""Mar.IA: núcleo local de laboratório, sem conectores ou LLM.
Dados sintéticos, operador local único. Não usar como serviço multiusuário.
"""
import sqlite3
import json
import uuid
from datetime import datetime, timezone, date
from pathlib import Path

KINDS = {"task", "appointment", "reminder", "memory"}
def now():
    return datetime.now(timezone.utc).isoformat()
def connect(path):
    c = sqlite3.connect(path)
    c.row_factory = sqlite3.Row
    c.executescript("""
    CREATE TABLE IF NOT EXISTS items(id TEXT PRIMARY KEY, kind TEXT NOT NULL,
      title TEXT NOT NULL, due TEXT, source TEXT NOT NULL, created TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS proposals(id TEXT PRIMARY KEY, payload TEXT NOT NULL,
      status TEXT NOT NULL, created TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, event TEXT NOT NULL,
      ref TEXT NOT NULL, at TEXT NOT NULL);
    """)
    return c
def validate(payload):
    if not isinstance(payload, dict) or set(payload) != {"kind","title","due"}:
        raise ValueError("Contrato inválido")
    if payload["kind"] not in KINDS or not isinstance(payload["title"],str) or not 1 <= len(payload["title"].strip()) <= 500:
        raise ValueError("Tipo ou título inválido")
    due = payload["due"]
    if due is not None:
        dt = datetime.fromisoformat(due)
        if dt.utcoffset() is None:
            raise ValueError("Data exige fuso")
        due = dt.astimezone(timezone.utc).isoformat()
    if payload["kind"] in {"appointment","reminder"} and due is None:
        raise ValueError("Data obrigatória")
    return {"kind":payload["kind"],"title":payload["title"].strip(),"due":due}
def audit(c,event,ref):
    c.execute("INSERT INTO audit(event,ref,at) VALUES(?,?,?)",(event,ref,now()))
def propose(c,payload):
    obj = validate(payload)
    pid = uuid.uuid4().hex
    with c:
        c.execute("INSERT INTO proposals VALUES(?,?,?,?)",(pid,json.dumps(obj),"pending",now()))
        audit(c,"proposed",pid)
    return {"id":pid,"status":"pending","payload":obj}
def decide(c,pid,approve):
    if type(approve) is not bool:
        raise ValueError("Decisão explícita obrigatória")
    with c:
        c.execute("BEGIN IMMEDIATE")
        row = c.execute("SELECT * FROM proposals WHERE id=?",(pid,)).fetchone()
        if row is None:
            raise ValueError("Proposta inexistente")
        if row["status"] != "pending":
            return {"id":pid,"status":row["status"]}
        status = "approved" if approve else "rejected"
        if approve:
            p = validate(json.loads(row["payload"]))
            c.execute("INSERT INTO items VALUES(?,?,?,?,?,?)",(pid,p["kind"],p["title"],p["due"],"local_operator",now()))
        c.execute("UPDATE proposals SET status=? WHERE id=?",(status,pid))
        audit(c,status,pid)
    return {"id":pid,"status":status}
def day(c,day_iso):
    d = date.fromisoformat(day_iso)
    rows = [dict(r) for r in c.execute("SELECT * FROM items ORDER BY due,id")]
    return {"day_utc":d.isoformat(),"appointments":[r for r in rows if r["kind"]=="appointment" and r["due"][:10]==d.isoformat()],
      "tasks":[r for r in rows if r["kind"]=="task"],
      "reminders":[r for r in rows if r["kind"]=="reminder" and r["due"][:10]<=d.isoformat()],
      "sources":["local_operator"],"unavailable":["Google Workspace","WhatsApp","LLM"],"timezone":"UTC"}
def memory(c,query):
    if not isinstance(query,str) or not query.strip():
        raise ValueError("Busca vazia")
    return [dict(r) for r in c.execute("SELECT * FROM items WHERE kind='memory' ORDER BY id") if query.casefold() in r["title"].casefold()]
def forget(c,item_id):
    with c:
        row=c.execute("DELETE FROM items WHERE id=? AND kind='memory'",(item_id,))
        if row.rowcount:
            c.execute("DELETE FROM proposals WHERE id=?",(item_id,))
            audit(c,"memory_deleted",item_id)
    return bool(row.rowcount)
def dispatch(c,request):
    """Interface tipada. Nenhuma autorização delegada a um modelo."""
    if not isinstance(request,dict):
        raise ValueError("Solicitação inválida")
    op=request.get("op")
    if op=="day" and set(request)=={"op","date"}:
        return day(c,request["date"])
    if op=="memory" and set(request)=={"op","query"}:
        return memory(c,request["query"])
    if op=="propose" and set(request)=={"op","payload"}:
        return propose(c,request["payload"])
    raise ValueError("Operação não autorizada ou ambígua")

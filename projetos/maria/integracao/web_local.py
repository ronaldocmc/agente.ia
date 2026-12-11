"""Mar.IA single-operator synthetic lab; never expose to a network."""
import argparse
import html
import json
import secrets
from contextlib import closing
from datetime import date
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
from urllib.parse import parse_qs
from authorization import open_gate,propose,decide,dispatch,ROLE_OP
from core import connect, propose as propose_record, decide as decide_record

from finance import open_finance, prepare as finance_prepare, decide as finance_decide, report as finance_report

def page(token,rows,result=None,ai=False,records=(),financial=()):
    e=html.escape
    listing=""
    for r in rows:
        ident=e(r["id"])
        listing+=f'<article><strong>{e(r["role"])}</strong> — {e(r["status"])}<pre>{e(r["request"])}</pre>'
        if r["status"]=="pending":
            listing+=f'<form method="post"><input type="hidden" name="token" value="{token}"><input type="hidden" name="id" value="{ident}"><button name="action" value="approve">Aprovar</button> <button name="action" value="reject">Recusar</button></form>'
        if r["status"]=="approved":
            listing+=f'<form method="post"><input type="hidden" name="token" value="{token}"><input type="hidden" name="id" value="{ident}"><button name="action" value="dispatch">Consultar</button></form>'
        listing+="</article>"
    record_list=""
    for r in records:
        ident=e(r["id"])
        record_list+=f'<article><strong>{e(r["status"])}</strong><pre>{e(r["payload"])}</pre>'
        if r["status"]=="pending":
            record_list+=f'<form method="post"><input type="hidden" name="token" value="{token}"><input type="hidden" name="record_id" value="{ident}"><button name="action" value="record_approve">Aprovar registro</button> <button name="action" value="record_reject">Recusar registro</button></form>'
        record_list+="</article>"
    record_form=f'<section><h2>Novo registro pessoal</h2><form method="post"><input type="hidden" name="token" value="{token}"><input type="hidden" name="action" value="record_propose"><label>Tipo <select name="kind"><option value="task">Tarefa</option><option value="appointment">Compromisso</option><option value="reminder">Lembrete</option><option value="memory">Nota</option></select></label><label>Título <input name="title" maxlength="500" required></label><label>Prazo ISO com fuso (quando necessário) <input name="due" placeholder="2026-12-15T14:00:00-03:00"></label><button>Propor registro</button></form></section><h2>Registros propostos</h2>{record_list or "<p>Nenhum registro proposto.</p>"}'
    finances=""
    for r in financial:
        ident=e(r["id"])
        finances+=f'<article>{e(r["status"])}<pre>{e(r["payload"])}</pre>'
        if r["status"]=="pending":
            finances+=f'<form method="post"><input type="hidden" name="token" value="{token}"><input type="hidden" name="finance_id" value="{ident}"><button name="action" value="finance_approve">Aprovar lançamento</button> <button name="action" value="finance_reject">Recusar lançamento</button></form>'
        finances+="</article>"
    finance_form=f'<section><h2>Finanças pessoais (BRL)</h2><form method="post"><input type="hidden" name="token" value="{token}"><input type="hidden" name="action" value="finance_prepare"><label>Tipo <select name="kind"><option value="expense">Despesa</option><option value="income">Receita</option></select></label><label>Valor em centavos <input name="cents" type="number" min="1" required></label><label>Categoria <input name="category" maxlength="80" required></label><label>Descrição <input name="description" maxlength="500" required></label><label>Data <input name="day" type="date" required></label><button>Propor lançamento</button></form><form method="post"><input type="hidden" name="token" value="{token}"><input type="hidden" name="action" value="finance_report"><label>Início <input name="start" type="date" required></label><label>Fim <input name="end" type="date" required></label><label>Categoria opcional <input name="category" maxlength="80"></label><button>Consultar livro-caixa</button></form>{finances}</section>'
    output="" if result is None else "<h2>Resultado</h2><pre>"+e(json.dumps(result,ensure_ascii=False,indent=2))+"</pre>"
    natural=f'<section><h2>Pergunte à Mar.IA</h2><form method="post"><input type="hidden" name="token" value="{token}"><input type="hidden" name="action" value="classify"><label>Pergunta <input name="text" maxlength="1000" required></label><label>Data UTC <input name="date" type="date" value="{date.today().isoformat()}"></label><label>Termo de busca, se memória <input name="query" maxlength="500"></label><button>Interpretar</button></form></section>' if ai else ''
    return f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Mar.IA</title><style>body{{font:16px system-ui;background:#f5f7fb;color:#17243b;max-width:780px;margin:2rem auto;padding:1rem}}article,section{{background:white;border:1px solid #d9e0eb;border-radius:12px;padding:1rem;margin:1rem 0}}label{{display:block;margin:.5rem 0}}input,select,button{{font:inherit;padding:.5rem;max-width:100%;box-sizing:border-box}}button{{background:#203e70;color:white;border:0;border-radius:6px;cursor:pointer}}pre{{white-space:pre-wrap;overflow-wrap:anywhere}}</style><main><h1>Mar.IA</h1><p>Assistente pessoal · laboratório local com dados sintéticos</p><section><h2>Nova consulta</h2><form method="post"><input type="hidden" name="token" value="{token}"><input type="hidden" name="action" value="propose"><label>Especialista <select name="role"><option value="agenda">Agenda</option><option value="tasks">Tarefas</option><option value="memory">Memória</option><option value="routines">Rotinas</option></select></label><label>Data UTC <input name="date" type="date" value="{date.today().isoformat()}"></label><label>Busca de memória <input name="query" maxlength="500"></label><button>Criar proposta</button></form></section>{natural}{record_form}{finance_form}<h2>Propostas de consulta</h2>{listing or "<p>Nenhuma proposta.</p>"}{output}</main></html>'''

def server(db,ledger,gate,port=8765,classifier=None):
    if len({Path(x).resolve() for x in (db,ledger,gate)})!=3:raise ValueError("Bancos distintos")
    if not Path(db).is_file():raise ValueError("Banco sintético existente obrigatório")
    token=secrets.token_hex(32)
    class Handler(BaseHTTPRequestHandler):
        def render(self,status=200,result=None):
            with closing(open_gate(gate)) as c:
                rows=list(c.execute("SELECT * FROM approvals ORDER BY rowid DESC LIMIT 100"))
            with closing(connect(db)) as core:
                records=list(core.execute("SELECT id,payload,status FROM proposals ORDER BY rowid DESC LIMIT 100"))
            with closing(open_finance(db)) as finance:
                financial=list(finance.execute('SELECT id,payload,status FROM finance_proposals ORDER BY rowid DESC LIMIT 100'))
            data=page(token,rows,result,ai=classifier is not None,records=records,financial=financial).encode()
            self.send_response(status)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header("X-Content-Type-Options","nosniff")
            self.end_headers();self.wfile.write(data)
        def valid(self):
            return self.path=="/" and self.headers.get("Host")==f"127.0.0.1:{self.server.server_port}"
        def do_GET(self):
            if not self.valid():self.send_error(403);return
            self.render()
        def do_POST(self):
            if not self.valid() or self.headers.get("Origin")!=f"http://127.0.0.1:{self.server.server_port}":
                self.send_error(403);return
            try:
                n=int(self.headers.get("Content-Length","0"))
                if not 0<n<=8192:raise ValueError()
                fields=parse_qs(self.rfile.read(n).decode(),keep_blank_values=True,strict_parsing=True,max_num_fields=10)
                if any(len(v)!=1 for v in fields.values()):raise ValueError()
                f={k:v[0] for k,v in fields.items()}
                if not secrets.compare_digest(f.pop("token",""),token):self.send_error(403);return
                action=f.pop("action")
                with closing(open_gate(gate)) as c:
                    if action=="finance_prepare" and set(f)=={"kind","cents","category","description","day"}:
                        if not f["cents"].isascii() or not f["cents"].isdigit() or len(f["cents"])>13:raise ValueError()
                        with closing(open_finance(db)) as finance:
                            result=finance_prepare(finance,{**f,"cents":int(f["cents"])})
                    elif action in ("finance_approve","finance_reject") and set(f)=={"finance_id"}:
                        with closing(open_finance(db)) as finance:
                            result=finance_decide(finance,f["finance_id"],action=="finance_approve")
                    elif action=="finance_report" and set(f)=={"start","end","category"}:
                        with closing(open_finance(db)) as finance:
                            result=finance_report(finance,f["start"],f["end"],f["category"] or None)
                    elif action=="record_propose" and set(f)=={"kind","title","due"}:
                        with closing(connect(db)) as core:
                            result=propose_record(core,{"kind":f["kind"],"title":f["title"],"due":f["due"] or None})
                    elif action in ("record_approve","record_reject") and set(f)=={"record_id"}:
                        with closing(connect(db)) as core:
                            result=decide_record(core,f["record_id"],action=="record_approve")
                    elif action=="propose" and set(f)=={"role","date","query"}:
                        role=f["role"]
                        if role not in ROLE_OP:raise ValueError()
                        req={"op":"memory","query":f["query"]} if role=="memory" else {"op":"day","date":f["date"]}
                        result=propose(c,role,req)
                    elif action=="classify" and classifier is not None and set(f)=={"text","date","query"}:
                        if not 1<=len(f["text"].strip())<=1000:raise ValueError()
                        route=classifier(f["text"])
                        if not isinstance(route,dict) or route.get("status")!="review_required" or route.get("executed") is not False:raise ValueError()
                        role=route.get("role")
                        if role not in ROLE_OP:result={"status":"unsupported","executed":False}
                        else:
                            req={"op":"memory","query":f["query"]} if role=="memory" else {"op":"day","date":f["date"]}
                            result=propose(c,role,req)
                    elif action in ("approve","reject") and set(f)=={"id"}:result={"status":decide(c,f["id"],action=="approve")}
                    elif action=="dispatch" and set(f)=={"id"}:result=dispatch(db,ledger,gate,f["id"])
                    else:raise ValueError()
                self.render(result=result)
            except (ValueError,KeyError,TypeError):self.render(400,{"error":"Operação recusada"})
    return HTTPServer(("127.0.0.1",port),Handler)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("db","ledger","gate"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--port",type=int,default=8765)
    p.add_argument("--synthetic",action="store_true",required=True)
    p.add_argument("--ai",action="store_true")
    a=p.parse_args()
    classifier=None
    if a.ai:
        from intelligent_router import classify
        classifier=classify
    with server(a.db,a.ledger,a.gate,a.port,classifier=classifier) as s:
        print(f"Mar.IA: http://127.0.0.1:{s.server_port}",flush=True)
        s.serve_forever()

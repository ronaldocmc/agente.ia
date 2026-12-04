"""Mar.IA local: terminal interativo, operador confiável, dados sintéticos.
Sem rede, LLM ou acesso a contas. Execute python projetos/maria/console.py.
"""
import argparse
import json
from contextlib import closing
from pathlib import Path
from datetime import datetime, timezone
from core import connect, dispatch, decide, forget

def show(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))
def pending(c):
    return [{"id":r["id"],"payload":json.loads(r["payload"]),"created":r["created"]}
            for r in c.execute("SELECT * FROM proposals WHERE status='pending' ORDER BY created,id")]
def review(c,pid,answer):
    if answer not in {"aprovar","recusar"}:
        raise ValueError("Use aprovar ou recusar")
    return decide(c,pid,answer=="aprovar")
def run(c,ask=input,output=show):
    while True:
        try:
            action=ask("\nMar.IA | dia / registrar / propostas / memoria / excluir / auditoria / sair: ").strip()
            if action=="sair": return
            if action=="dia":
                day=ask("Data UTC (AAAA-MM-DD; vazio=hoje): ").strip() or datetime.now(timezone.utc).date().isoformat()
                output(dispatch(c,{"op":"day","date":day}))
            elif action=="registrar":
                kind=ask("Tipo (task, appointment, reminder, memory): ").strip()
                title=ask("Título fictício: ").strip()
                due=ask("Data ISO com fuso (vazio se opcional): ").strip() or None
                p=dispatch(c,{"op":"propose","payload":{"kind":kind,"title":title,"due":due}})
                output(p)
                answer=ask("aprovar / recusar / depois: ").strip()
                if answer in {"aprovar","recusar"}: output(review(c,p["id"],answer))
            elif action=="propostas":
                output(pending(c))
                pid=ask("ID da proposta (vazio=voltar): ").strip()
                if pid:
                    matches=[p for p in pending(c) if p["id"]==pid]
                    if not matches: raise ValueError("Proposta não pendente")
                    output(matches[0])
                    answer=ask("aprovar / recusar / depois: ").strip()
                    if answer in {"aprovar","recusar"}: output(review(c,pid,answer))
            elif action=="memoria":
                output(dispatch(c,{"op":"memory","query":ask("Buscar: ")}))
            elif action=="excluir":
                pid=ask("ID da memória: ").strip()
                if ask("Confirme com excluir: ").strip()=="excluir": output({"deleted":forget(c,pid)})
            elif action=="auditoria":
                output([dict(r) for r in c.execute("SELECT * FROM audit ORDER BY id")])
            else: output({"error":"Operação desconhecida"})
        except (EOFError,KeyboardInterrupt): return
        except (ValueError,TypeError,KeyError) as exc: output({"error":str(exc)})
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",type=Path,required=True,help="Arquivo SQLite exclusivo do laboratório Mar.IA")
    a=p.parse_args()
    print("Mar.IA — laboratório local. Utilize somente dados sintéticos. Fuso do painel: UTC.")
    with closing(connect(a.db)) as c: run(c)
if __name__=="__main__": main()

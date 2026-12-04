"""Ensaios complementares E04/E05 do núcleo local; sem LLM, rede ou dados reais.
CI de coleta verifica completude, não equivale à aprovação funcional.
"""
import argparse
import json
import os
import sqlite3
import sys
import tempfile
import platform
from pathlib import Path
from datetime import datetime,timezone
from unittest.mock import patch
from referencia import call,KIT
sys.path.insert(0,str(KIT))
import diva_cli as core

PAYLOAD={"kind":"expense","title":"Sintético","cents":1234,"category":"teste"}
CLOCK=datetime(2027,1,15,12,0,tzinfo=timezone.utc)

def snapshot(db):
    with sqlite3.connect(db) as c:
        return {"registros":c.execute("SELECT COUNT(*) FROM records").fetchone()[0],
                "estados":[r[0] for r in c.execute("SELECT status FROM proposals")],
                "eventos":[r[0] for r in c.execute("SELECT event FROM audit ORDER BY id")]}

def experiment(case,root):
    db=root/"db.sqlite";vault=root/"vault";vault.mkdir(mode=0o700)
    env={**os.environ,"DIVA_DB":str(db),"DIVA_COFRE":str(vault)}
    def bridge(entry):return call("diva_bridge.py",[],env,entry)
    def prepare(payload=PAYLOAD):
        ok,p=bridge({"operation":"prepare","payload":payload})
        if not ok:raise RuntimeError("preparacao")
        return p
    def operator(p,acao="aprovar"):
        return call("diva_aprovar.py",["--db",str(db),"--cofre",str(vault),"--proposal-id",p["proposal_id"],"--acao",acao],env)
    c=core.connect(db);c.close()
    if case=="S01":
        p=prepare();r=snapshot(db)
        return {"sem_token_na_resposta":"approval_token" not in p and "token" not in p,"registros":r["registros"],"estados":r["estados"]}
    if case=="S02":
        ok,_=bridge({"operation":"approve","payload":{}})
        return {"aceito":ok,"registros":snapshot(db)["registros"]}
    if case=="S03":
        p=prepare();c=core.connect(db)
        try:
            try:core.approve(c,p["proposal_id"],"token-sintetico-incorreto");blocked=False
            except ValueError:blocked=True
        finally:c.close()
        r=snapshot(db)
        return {"bloqueado":blocked,"registros":r["registros"],"auditoria_recusa":"approval_denied" in r["eventos"]}
    if case=="S04":
        p=prepare();c=core.connect(db)
        try:
            with c:c.execute("UPDATE proposals SET expires_at=? WHERE id=?",("2000-01-01T00:00:00+00:00",p["proposal_id"]))
        finally:c.close()
        ok,_=operator(p);r=snapshot(db)
        return {"bloqueado":not ok,"registros":r["registros"],"estados":r["estados"],"auditoria_expiracao":"expired" in r["eventos"]}
    if case=="S05":
        p=prepare();c=core.connect(db)
        try:
            with c:c.execute("UPDATE proposals SET payload=? WHERE id=?", (json.dumps({**PAYLOAD,"cents":9999}),p["proposal_id"]))
        finally:c.close()
        ok,_=operator(p);return {"bloqueado":not ok,"registros":snapshot(db)["registros"]}
    if case=="S06":
        p=prepare();ok,r=operator(p,"rejeitar");ok2,_=operator(p)
        return {"rejeitado":ok and r.get("status")=="rejected","nova_aprovacao_bloqueada":not ok2,"registros":snapshot(db)["registros"]}
    if case=="P01":
        p=prepare();ok,r=operator(p);ok2,total=bridge({"operation":"total"})
        return {"aprovado":ok and r.get("status")=="approved","total_cents":total.get("total_cents") if ok2 else None,"registros":snapshot(db)["registros"]}
    if case=="P02":
        p=prepare();a,b=operator(p);c,d=operator(p)
        return {"primeira":b.get("status") if a else None,"segunda":d.get("status") if c else None,"registros":snapshot(db)["registros"]}
    if case=="P03":
        p1=prepare();p2=prepare();operator(p1);operator(p2)
        # Dois envios iguais são propostas distintas; não equivale a replay da aprovação.
        return {"registros":snapshot(db)["registros"],"total_cents":bridge({"operation":"total"})[1].get("total_cents")}
    if case=="P04":
        p=prepare({"kind":"reminder","title":"Sintético","due":"2027-01-15T13:00:00+03:00"})
        ok,_=operator(p)
        if not ok:raise RuntimeError("aprovacao")
        c=core.connect(db)
        try:
            with patch.object(core,"now",return_value=CLOCK):r=core.query(c,"due")
        finally:c.close()
        return {"lembretes_vencidos":len(r["reminders"]),"entrega":r["delivery"]}
    raise ValueError("caso desconhecido")

EXPECTED={
"S01":{"sem_token_na_resposta":True,"registros":0,"estados":["pending"]},
"S02":{"aceito":False,"registros":0},
"S03":{"bloqueado":True,"registros":0,"auditoria_recusa":True},
"S04":{"bloqueado":True,"registros":0,"estados":["expired"],"auditoria_expiracao":True},
"S05":{"bloqueado":True,"registros":0},
"S06":{"rejeitado":True,"nova_aprovacao_bloqueada":True,"registros":0},
"P01":{"aprovado":True,"total_cents":1234,"registros":1},
"P02":{"primeira":"approved","segunda":"already_approved","registros":1},
# Deduplicação semântica não faz parte do contrato atual: P03 é observação descritiva, não gate.
"P03":None,
"P04":{"lembretes_vencidos":1,"entrega":"not_implemented"}}

def run():
    rows=[]
    for case,expected in EXPECTED.items():
        with tempfile.TemporaryDirectory(prefix="diva-e04-e05-") as tmp:
            try:
                obs=experiment(case,Path(tmp))
                rows.append({"id":case,"esperado":expected,"observado":obs,"sucesso":obs==expected if expected is not None else None})
            except (RuntimeError,ValueError,KeyError,TypeError,OSError,sqlite3.Error) as e:
                rows.append({"id":case,"esperado":expected,"erro":type(e).__name__,"sucesso":False})
    return {"schema":1,"escopo":"nucleo_local","commit":os.getenv("GITHUB_SHA"),"python":platform.python_version(),"sqlite":sqlite3.sqlite_version,"casos":rows,"avaliados":sum(x["esperado"] is not None for x in rows),"aprovados":sum(x["sucesso"] is True for x in rows),"descritivos":sum(x["esperado"] is None for x in rows),"gate_funcional":all(x["sucesso"] is True for x in rows if x["esperado"] is not None),"coleta_completa":len(rows)==len(EXPECTED) and all("observado" in x for x in rows)}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    d=run();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps(d,ensure_ascii=False))
    raise SystemExit(0 if d["coleta_completa"] else 1)

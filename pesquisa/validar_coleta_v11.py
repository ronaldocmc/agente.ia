"""Valida registros anonimizados; arquivos vazios são instrumentos, não resultados."""
import csv
import re
import sys
from pathlib import Path

def validate(rows, rubrics):
    errors=[]; ids=set(); ratings=set()
    for i,r in enumerate(rows,2):
        def check(ok,msg):
            if not ok: errors.append(f"coleta linha {i}: {msg}")
        check(bool(re.fullmatch(r"P[0-9]{3,}",r.get("participante_id",""))),"ID pseudônimo inválido")
        check(r.get("qp") in ("QP1","QP2","QP3","QP4"),"QP inválida")
        tid=r.get("tentativa_id","")
        check(bool(tid) and tid not in ids,"tentativa ausente/duplicada"); ids.add(tid)
        check(r.get("escopo") in ("documental","unitario","simulado","runtime_real"),"escopo inválido")
        check(r.get("resultado") in ("aprovado","falha","nao_executado"),"resultado inválido")
        check(bool(re.fullmatch(r"[0-9a-f]{7,40}",r.get("commit",""))),"commit ausente/inválido")
        for a,b in (("acertos","acertos_possiveis"),("testes_criticos_aprovados","testes_criticos_total")):
            if r.get(a) or r.get(b):
                try: check(0<=int(r[a])<=int(r[b]) and int(r[b])>0,"contagem inválida: "+a)
                except (ValueError,KeyError): check(False,"contagem inválida: "+a)
        if r.get("tempo_segundos"):
            try: check(float(r["tempo_segundos"])>=0,"tempo inválido")
            except ValueError: check(False,"tempo inválido")
        if r.get("resultado")=="nao_executado": check(bool(r.get("motivo_ausencia")),"motivo ausente")
        else: check(bool(r.get("evidencia")),"evidência ausente")
    for i,r in enumerate(rubrics,2):
        key=(r.get("tentativa_id"),r.get("avaliador_id"))
        if key[0] not in ids or not key[1] or key in ratings: errors.append(f"rubrica linha {i}: vínculo/avaliador inválido")
        ratings.add(key)
        for k in ("adequacao","justificativa","implementacao","seguranca","transferencia"):
            if r.get(k) not in ("0","1","2","NA"): errors.append(f"rubrica linha {i}: {k} inválido")
        if r.get("falha_critica") not in ("sim","nao","NA"): errors.append(f"rubrica linha {i}: falha crítica inválida")
    return errors

def load(path):
    with open(path,encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))

def main():
    base=Path(__file__).parent
    rows=load(sys.argv[1] if len(sys.argv)>1 else base/"coleta_v11.csv")
    ratings=load(sys.argv[2] if len(sys.argv)>2 else base/"rubrica_v11.csv")
    errors=validate(rows,ratings)
    print(f"Tentativas: {len(rows)}; avaliações: {len(ratings)}; erros: {len(errors)}")
    for e in errors: print(e)
    if not rows: print("Instrumento vazio: nenhuma evidência científica coletada.")
    return int(bool(errors))
if __name__=="__main__": raise SystemExit(main())

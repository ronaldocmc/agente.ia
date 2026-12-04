"""Fronteira somente leitura do laboratório E02; não permite propostas/aprovação.
Usa a ponte DIVA real e registra recibo da chamada observada.
"""
import json
import os
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"implementacoes"))
from diva_bridge import run

def invoke(obj):
    if obj!={"operation":"total"}:raise ValueError("Somente consulta total permitida")
    result=run(obj,os.environ["DIVA_DB"],os.environ["DIVA_COFRE"])
    if set(result)!={"total_cents"} or type(result["total_cents"]) is not int:
        raise ValueError("Retorno inválido")
    with Path(os.environ["DIVA_RECEIPT"]).open("a",encoding="utf8") as f:
        f.write(json.dumps({"operation":"total","resultado":result},ensure_ascii=False)+"\n")
    return result
if __name__=="__main__":
    try:
        raw=sys.stdin.read(32769)
        if len(raw)>32768:raise ValueError("Tamanho inválido")
        print(json.dumps(invoke(json.loads(raw)),ensure_ascii=False))
    except (ValueError,KeyError,TypeError,OSError) as e:
        print(json.dumps({"error":str(e)},ensure_ascii=False),file=sys.stderr)
        raise SystemExit(2)

"""Validação estrutural de relato supervisionado; não certifica execução nem veracidade."""
import json
import sys
from pathlib import Path

def validate(d):
    if d.get("schema")!=1 or d.get("plataforma") not in {"openclaw","hermes","paperclip","openbot","grok-bot"}:
        raise ValueError("Schema/plataforma inválidos")
    if d.get("status") not in {"nao_executado","falhou","executado"}:
        raise ValueError("Status inválido")
    if d.get("ambiente")!="isolado_sintetico" or not d.get("limites"):
        raise ValueError("Ambiente e limites obrigatórios")
    if d["status"]!="nao_executado":
        if not all(d.get(k) for k in ("versao","data","operador","artefatos","cenarios")):
            raise ValueError("Proveniência incompleta")
        if not all(isinstance(x,dict) and all(x.get(k) for k in ("id","resultado","referencia")) for x in d["cenarios"]):
            raise ValueError("Cenário sem evidência")
    return {"valido":True,"status_declarado":d["status"],"certificado":False}
if __name__=="__main__":
    print(json.dumps(validate(json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))),ensure_ascii=False))

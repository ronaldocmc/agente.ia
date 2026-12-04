"""Ponte local Mar.IA para consultas Hermes; sem aprovação ou escrita de negócios."""
import json
import os
import sys
from contextlib import closing
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core import dispatch
import sqlite3

def query(db,request):
    if not isinstance(request,dict) or request.get("op") not in ("day","memory"):
        raise ValueError("Operação não autorizada")
    uri=Path(db).resolve().as_uri()+"?mode=ro"
    with closing(sqlite3.connect(uri,uri=True)) as c:
        c.row_factory=sqlite3.Row
        c.execute("PRAGMA query_only=ON")
        return dispatch(c,request)

def main():
    try:
        if os.environ.get("MARIA_LAB_MODE")!="synthetic":
            raise ValueError("Laboratório não habilitado")
        raw=sys.stdin.read(16385)
        if len(raw)>16384: raise ValueError("Entrada excede limite")
        result=query(os.environ["MARIA_DB"],json.loads(raw))
        print(json.dumps({"ok":True,"result":result},ensure_ascii=False))
    except (ValueError,TypeError,KeyError,OSError,sqlite3.Error):
        print(json.dumps({"ok":False,"error":"Consulta recusada ou indisponível"}))
if __name__=="__main__": main()

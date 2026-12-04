"""Jornada sintética reproduzível; banco temporário independente."""
import json
import tempfile
from pathlib import Path
from core import connect, dispatch, decide
def main():
    with tempfile.TemporaryDirectory() as root:
        c=connect(Path(root)/"maria.db")
        try:
            for kind,title,due in [
                ("appointment","Reunião fictícia","2026-12-04T10:00:00-03:00"),
                ("task","Revisar relatório fictício",None),
                ("reminder","Revisar agenda fictícia","2026-12-04T16:00:00-03:00"),
                ("memory","Projeto fictício: referência de pesquisa",None)]:
                p=dispatch(c,{"op":"propose","payload":{"kind":kind,"title":title,"due":due}})
                decide(c,p["id"],True)
            print(json.dumps({"day":dispatch(c,{"op":"day","date":"2026-12-04"}),"memory":dispatch(c,{"op":"memory","query":"pesquisa"})},ensure_ascii=False,indent=2))
        finally: c.close()
if __name__=="__main__": main()

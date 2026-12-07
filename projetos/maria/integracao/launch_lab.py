"""Launch an isolated disposable synthetic workspace, no existing personal data."""
import argparse
from pathlib import Path
from contextlib import closing
from web_local import server
from core import connect,propose,decide

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--work",type=Path,required=True)
    p.add_argument("--port",type=int,default=8765)
    p.add_argument("--ai",action="store_true")
    a=p.parse_args()
    classifier=None
    if a.ai:
        from intelligent_router import classify
        classifier=classify
    a.work.mkdir(mode=0o700,parents=True,exist_ok=False)
    db=a.work/"core.db"
    with closing(connect(db)) as c:
        for kind,title,due in [("task","Revisar projeto fictício",None),("memory","Pesquisa sintética",None)]:
            item=propose(c,{"kind":kind,"title":title,"due":due});decide(c,item["id"],True)
    with server(db,a.work/"ledger.db",a.work/"gate.db",a.port,classifier=classifier) as s:
        print(f"Mar.IA (laboratório): http://127.0.0.1:{s.server_port}",flush=True)
        try:s.serve_forever()
        except KeyboardInterrupt:pass
if __name__=="__main__":main()

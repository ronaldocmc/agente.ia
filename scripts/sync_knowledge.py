"""Gera o grafo e o índice de busca a partir do registro editorial.
Uso: python scripts/sync_knowledge.py [--check]
"""
import argparse,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");a=p.parse_args()
    data=json.loads((ROOT/"knowledge/registry.json").read_text(encoding="utf-8"))
    g=data["graph"]; ids=[n["id"] for n in g["nodes"]]; assert len(ids)==len(set(ids))
    assert all(e["source"] in ids and e["target"] in ids for e in g["edges"])
    # JSON compacto compatível com o navegador; não modifica relações curadas.
    graph="window.WIKI_GRAFO = "+json.dumps(g,ensure_ascii=False,separators=(",",":"))+";\n"
    path=ROOT/"assets/grafo-data.js"
    old=path.read_text(encoding="utf-8")
    if a.check: assert json.loads(old.split("=",1)[1].strip().rstrip(";"))==g,"Grafo desatualizado"
    else: path.write_text(graph,encoding="utf-8")
    path=ROOT/"assets/site.js"; old=path.read_text(encoding="utf-8")
    m=re.search(r"const index=(\[[\s\S]*?\]);",old);assert m
    if a.check: assert json.loads(m.group(1))==data["search"],"Busca desatualizada"
    else: path.write_text(old[:m.start(1)]+json.dumps(data["search"],ensure_ascii=False,separators=(",",":"))+old[m.end(1):],encoding="utf-8")
    cfg=json.loads((ROOT/"knowledge/navigation.json").read_text(encoding="utf-8"))
    groups=[{"label":g["label"],"links":[{"url":u,"title":cfg["labels"].get(u,u)} for u in g["paths"]]} for g in cfg["groups"]]
    old=path.read_text(encoding="utf-8")
    m=re.search(r"const sharedNavigation=(\[[\s\S]*?\]);",old);assert m
    if a.check: assert json.loads(m.group(1))==groups,"Navegação desatualizada"
    else: path.write_text(old[:m.start(1)]+json.dumps(groups,ensure_ascii=False,separators=(",",":"))+old[m.end(1):],encoding="utf-8")
    print(f"{len(ids)} nós; {len(g['edges'])} relações; {len(data['search'])} entradas de busca")
if __name__=="__main__": main()

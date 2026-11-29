"""Inventário de páginas e metadados — sem dependências externas.
Não altera conteúdos ou relações semânticas legadas.
"""
import json, re, argparse
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
ROOT = Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.title=[]; self.in_title=False; self.ids=set(); self.links=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=="title": self.in_title=True
        if a.get("id"): self.ids.add(a["id"])
        if tag=="a" and a.get("href"): self.links.append(a["href"])
    def handle_endtag(self, tag):
        if tag=="title": self.in_title=False
    def handle_data(self, data):
        if self.in_title: self.title.append(data)
def kind(path):
    if path.startswith("conceito-"): return "Conceito"
    if path.startswith("fichas/"): return "Tecnologia"
    if path.startswith(("laboratorios/","formacao-individual-","lab-expansao-")): return "Laboratório"
    if path.startswith("estudos/"): return "Aplicação"
    return "Página"
def main():
    p=argparse.ArgumentParser(); p.add_argument("--strict",action="store_true"); args=p.parse_args()
    config=json.loads((ROOT/"knowledge/navigation.json").read_text(encoding="utf-8"))
    pages={}
    for file in sorted(ROOT.rglob("*.html")):
        rel=file.relative_to(ROOT).as_posix()
        if any(part.startswith(".") or part in {"node_modules","vendor"} for part in file.relative_to(ROOT).parts): continue
        page=Page(); page.feed(file.read_text(encoding="utf-8",errors="replace"))
        pages[rel]=page
    entries=[]
    for rel,page in pages.items():
        item={"id":"page:"+rel,"url":rel,"title":" ".join("".join(page.title).split()) or rel,"type":kind(rel)}
        item.update(config["overrides"].get(rel,{})); entries.append(item)
    missing=[]
    for group in config["groups"]:
        for path in group["paths"]:
            if path not in pages: missing.append(path)
    broken=[]
    for rel,page in pages.items():
        for href in page.links:
            u=urlsplit(href)
            if u.scheme or u.netloc or u.path.startswith("/"): continue
            if not u.path:
                if u.fragment and unquote(u.fragment) not in page.ids: broken.append({"source":rel,"href":href,"reason":"anchor"})
                continue
            target=(ROOT/rel).parent/unquote(u.path)
            if target.is_dir(): target=target/"index.html"
            if not target.exists(): broken.append({"source":rel,"href":href,"reason":"missing"})
            elif u.fragment and target.suffix==".html":
                try: target_rel=target.resolve().relative_to(ROOT).as_posix()
                except ValueError: continue
                if target_rel in pages and unquote(u.fragment) not in pages[target_rel].ids: broken.append({"source":rel,"href":href,"reason":"anchor"})
    graph_path=ROOT/"assets/grafo-data.js"
    graph=json.loads(graph_path.read_text(encoding="utf-8").split("=",1)[1].strip().rstrip(";"))
    nodes=graph["nodes"]; edges=graph["edges"]; ids={n["id"] for n in nodes}
    duplicate_nodes=len(nodes)-len(ids)
    dangling=[e for e in edges if e["source"] not in ids or e["target"] not in ids]
    graph_pages={n.get("href","").split("#")[0] for n in nodes}
    missing_graph=[e["url"] for e in entries if e["type"] in {"Conceito","Tecnologia"} and e["url"] not in graph_pages and not any(n["id"]==("c:"+Path(e["url"]).stem.removeprefix("conceito-") if e["type"]=="Conceito" else "t:"+Path(e["url"]).stem) for n in nodes)]
    graph_audit={"nodes":len(nodes),"edges":len(edges),"duplicate_ids":duplicate_nodes,"dangling_edges":dangling,"unindexed_concepts_and_technologies":missing_graph}
    counts={}
    for e in entries: counts[e["type"]]=counts.get(e["type"],0)+1
    data={"version":1,"entries":entries,"groups":config["groups"],"counts":counts}
    (ROOT/"assets/knowledge-index.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (ROOT/"knowledge/audit.json").write_text(json.dumps({"counts":counts,"missing_navigation":missing,"broken_relative_links":broken,"graph":graph_audit},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"counts":counts,"missing_navigation":missing,"broken_relative_links":len(broken),"graph_nodes":len(nodes),"graph_edges":len(edges),"missing_graph":len(missing_graph)},ensure_ascii=False))
    if missing or duplicate_nodes or dangling or (args.strict and (broken or missing_graph)): raise SystemExit(1)
if __name__=="__main__": main()

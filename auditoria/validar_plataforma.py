"""Auditoria estática reproduzível; não certifica semântica ou runtimes."""
import argparse
import collections
import json
import re
import subprocess
import shutil
import unicodedata
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
SKIP = {".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache"}
def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))
def js_json(path, prefix):
    text = (ROOT / path).read_text(encoding="utf-8").strip()
    if not text.startswith(prefix) or not text.endswith(";"):
        raise ValueError("Formato inesperado: " + path)
    return json.loads(text[len(prefix):-1].strip())
def duplicates(values):
    return sorted(str(k) for k, n in collections.Counter(values).items() if n > 1)
def relative(target, page):
    return target.relative_to(ROOT).as_posix()

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.ids, self.headings, self.h1 = [], [], [], 0
        self.heading = None
        self.has_lang = False
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.has_lang = bool(attrs.get("lang"))
        if attrs.get("id"):
            self.ids.append(attrs["id"])
        for attr in ("href", "src"):
            if attrs.get(attr):
                self.links.append(attrs[attr])
        if tag in ("h1", "h2", "h3"):
            self.heading = tag
            self.h1 += tag == "h1"
    def handle_endtag(self, tag):
        if tag == self.heading:
            self.heading = None
    def handle_data(self, data):
        if self.heading:
            self.headings.append(data)

def normalize(text):
    return "".join(c for c in unicodedata.normalize("NFD", text.lower())
                   if not unicodedata.combining(c))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="auditoria/resultado.json")
    parser.add_argument("--strict-links", action="store_true", help="Falhar também por links internos HTML ausentes")
    args = parser.parse_args()
    errors, warnings, counts = [], [], {}
    def require(ok, msg):
        if not ok:
            errors.append(msg)
    registry = load("knowledge/registry.json")
    graph = js_json("assets/grafo-data.js", "window.WIKI_GRAFO =")
    sem = load("assets/base-semantica.json")
    semjs = js_json("assets/base-semantica.js", "window.AGENTEIA_SEMANTICA=")
    require(registry["graph"] == graph, "Registro e grafo JS divergentes")
    require(sem == semjs, "Base semântica JSON/JS divergente")
    for label, nodes, relations in [("grafo", graph["nodes"], graph["edges"]),
                                    ("semantica", sem["entities"], sem["relations"])]:
        ids = [n["id"] for n in nodes]
        index = set(ids)
        require(not duplicates(ids), label + ": IDs duplicados " + str(duplicates(ids)))
        missing = [(r["source"], r["target"]) for r in relations
                   if r["source"] not in index or r["target"] not in index]
        require(not missing, label + ": relações órfãs " + str(missing[:20]))
        counts[label] = {"entidades": len(ids), "relacoes": len(relations)}
    require({n["id"] for n in graph["nodes"]} <= {n["id"] for n in sem["entities"]},
            "Nós do grafo ausentes na base semântica")
    site = (ROOT / "assets/site.js").read_text(encoding="utf-8")
    search = json.loads(re.search(r"const index=(\[.*?\]);", site, re.S).group(1))
    nav = json.loads(re.search(r"const sharedNavigation=(\[.*?\]);", site, re.S).group(1))
    require(search == registry["search"], "Pesquisa JS e registro divergentes")
    canonical = load("knowledge/navigation.json")
    require([(g["label"], g["paths"]) for g in canonical["groups"]] ==
            [(g["label"], [l["url"] for l in g["links"]]) for g in nav],
            "Navegação JSON e JS divergentes")
    counts["pesquisa"] = len(search)
    def resolve(url, page):
        parts = urlsplit(url)
        if parts.scheme or parts.netloc or url.startswith("//"):
            return None
        path = unquote(parts.path)
        if not path:
            return page
        if path.startswith("/"):
            # URLs absolutas de domínio precisam de revisão do prefixo Pages.
            return None
        target = (page.parent / path).resolve()
        if not target.is_relative_to(ROOT):
            return False
        if target.is_dir():
            target /= "index.html"
        return target
    def verify_target(url, context):
        target = resolve(url, ROOT / "index.html")
        require(target is not False and (target is None or target.is_file()), context + ": " + url)
    for row in search:
        verify_target(row["url"], "Pesquisa")
    for group in canonical["groups"]:
        for url in group["paths"]:
            verify_target(url, "Navegação")
    for n in graph["nodes"]:
        if n.get("href"):
            verify_target(n["href"], "Grafo")
    pages = [p for p in ROOT.rglob("*.html") if not SKIP.intersection(p.relative_to(ROOT).parts)]
    parsed = {}
    for page in pages:
        parser = Page()
        parser.feed(page.read_text(encoding="utf-8"))
        parsed[page] = parser
    broken = []
    for page, parser in parsed.items():
        name = relative(page, page)
        for url in parser.links:
            target = resolve(url, page)
            if target is False or (target is not None and not target.is_file()):
                broken.append({"pagina": name, "link": url})
        if not parser.has_lang or parser.h1 != 1 or duplicates(parser.ids):
            warnings.append({"pagina": name, "problema": "lang, H1 ou IDs HTML requerem revisão"})
    counts["paginas_html"] = len(pages)
    counts["links_internos_ausentes"] = len(broken)
    if args.strict_links:
        require(not broken, "Links internos ausentes: consulte relatório")
    critical = {"index.html", "orientador-aprendizagem.html", "qualidade-laboratorios.html",
                "gestao-segredos.html", "unesp-ia-vault.html",
                "laboratorios/vault/index.html", "laboratorios/vault/comparativo.html",
                "laboratorios/vault/implantacao-independente.html"}
    critical |= {"laboratorios/vault/lab%02d.html" % i for i in range(1, 17)}
    for name in critical:
        require((ROOT / name).is_file(), "Página prioritária ausente: " + name)
    # A auditoria global sinaliza links antigos; os novos LABs são bloqueantes.
    for row in broken:
        if row["pagina"].startswith("laboratorios/vault/"):
            errors.append("Link da trilha Vault ausente: " + row["pagina"] + " -> " + row["link"])
    criteria = {"finalidade": ["o que", "objetivo", "aplicacao", "finalidade"],
                "arquitetura": ["arquitetura", "componentes"],
                "decisao": ["quando", "criterios de decisao", "limitacoes"],
                "implantacao": ["instalacao", "implantacao", "execucao"],
                "seguranca": ["seguranca", "guardrails", "autorizacao"],
                "laboratorio": ["laboratorio", "experimentacao", "pratica"],
                "referencias": ["referencias", "documentacao", "fontes"]}
    fichas = []
    for page, parser in parsed.items():
        if page.parent != ROOT / "fichas":
            continue
        headings = normalize(" ".join(parser.headings))
        present = {key: any(term in headings for term in terms) for key, terms in criteria.items()}
        fichas.append({"pagina": relative(page, page), "indicadores_por_titulo": present,
                       "revisao_manual": [key for key, found in present.items() if not found]})
    counts["fichas"] = len(fichas)
    counts["fichas_com_indicadores_a_revisar"] = sum(bool(f["revisao_manual"]) for f in fichas)
    js_files = [p for p in (ROOT / "assets").glob("*.js")] + list((ROOT / "laboratorios/vault").glob("*.js"))
    if shutil.which("node"):
        for path in js_files:
            run = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True, timeout=30)
            require(run.returncode == 0, "Sintaxe JS: " + relative(path, path))
        counts["js_verificados"] = len(js_files)
    else:
        warnings.append({"problema": "Node indisponível; sintaxe JS não verificada"})
    report = {"data_utc": datetime.now(timezone.utc).isoformat(),
              "escopo": "Auditoria estática; indicadores de ficha são heurísticos, não validação de conteúdo.",
              "contagens": counts, "erros_bloqueantes": errors, "avisos": warnings,
              "links_ausentes": broken, "fichas": fichas}
    output = ROOT / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"contagens": counts, "erros_bloqueantes": errors, "links_ausentes": broken}, ensure_ascii=False, indent=2))
    return int(bool(errors))

if __name__ == "__main__":
    raise SystemExit(main())

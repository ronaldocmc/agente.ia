"""EV03/EV04: contratos e inventário editorial, não certificação factual."""
import csv
import json
import re
import unicodedata
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
ROOT = Path(__file__).resolve().parents[1]
STATES = {"Sim", "Não", "Via integração", "Não confirmado", "Não se aplica"}
KEYS = ("proprio", "local", "sem_assinatura", "offline")
RULES = {
    "relacionado_a": {("conceito","conceito"),("tecnologia","conceito"),("tecnologia","laboratorio")},
    "avaliar_implantacao": {("tecnologia","conceito")},
    "suporta": {("tecnologia","conceito")},
    "serve_a": {("tecnologia","conceito")},
    "implementa": {("tecnologia","conceito")},
    "experimentado_em": {("tecnologia","laboratorio")},
    "comparado_em": {("tecnologia","laboratorio")},
    "estudar_com": {("tecnologia","laboratorio")},
    "estudado_em": {("estudo","laboratorio"),("conceito","laboratorio"),("projeto","laboratorio")},
    "ensina": {("laboratorio","conceito")},
    "ensinado_em": {("tecnologia","laboratorio")},
    "atua_em": {("tecnologia","categoria")},
    "apoia": {("tecnologia","conceito")},
    "abrange": {("conceito","conceito")},
    "contem": {("laboratorio","laboratorio")},
    "inclui": {("laboratorio","laboratorio")},
    "usa_como_referencia": {("laboratorio","tecnologia")},
    "tecnologia_proposta": {("projeto","tecnologia")},
    "materializa_proposta_de": {("projeto","conceito")},
    "simula": {("laboratorio","projeto")},
    "candidato_para": {("tecnologia","estudo")},
    "expoe_ferramentas": {("conceito","conceito")},
    "requer": {("requisito","capacidade")},
    "capacidade_candidata": {("tecnologia","capacidade"),("solucao","capacidade")},
    "menciona_tecnologia": {("conceito","tecnologia")},
    "menciona_conceito": {("tecnologia","conceito")},
    "classificado_em": {("tecnologia","categoria")},
    "produziu_evidencia": {("teste","evidencia")},
    "estuda": {("percurso","tecnologia")},
    "propoe_laboratorio": {("percurso","laboratorio")},
}
CRITERIA = {
    "finalidade": ("descricao","finalidade","o que","conceito","objetivo"),
    "arquitetura": ("arquitetura","responsabilidades","componentes"),
    "decisao": ("quando utilizar","quando evitar","criterios de selecao","comparar","limitacao"),
    "implantacao": ("implantacao","instalacao","configuracao","preparar","dependencias"),
    "seguranca": ("seguranca","permissoes","autorizacao","guardrails","menor privilegio"),
    "experimentacao": ("experimento","laboratorio","pratica","implementar","testar"),
    "referencias": ("fontes","documentacao","referencias","codigo"),
}
def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD",s.lower()) if not unicodedata.combining(c))
class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.main=False; self.parts=[]; self.links=[]; self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="main": self.main=True
        if a.get("id"): self.ids.add(a["id"])
        if self.main and tag=="a" and a.get("href"): self.links.append(a["href"])
    def handle_endtag(self,tag):
        if tag=="main": self.main=False
    def handle_data(self,data):
        if self.main: self.parts.append(data)
def main():
    db=json.loads((ROOT/"assets/base-semantica.json").read_text(encoding="utf8"))
    E={e["id"]:e for e in db["entities"]}; R=db["relations"]; profiles=db["implantacao_custos"]["profiles"]
    errors=[]; warnings=[]
    def require(ok,msg):
        if not ok: errors.append(msg)
    def file_for(url):
        u=urlsplit(url)
        if u.scheme or u.netloc: return None
        p=(ROOT/unquote(u.path)).resolve()
        if not p.is_relative_to(ROOT): return False
        if p.is_dir(): p/= "index.html"
        return p
    require(len(E)==len(db["entities"]),"Entidades duplicadas")
    keys=[(r["source"],r["target"],r["type"]) for r in R]
    require(len(keys)==len(set(keys)),"Relações duplicadas")
    for r in R:
        s,t=r["source"],r["target"]
        require(s in E and t in E and s!=t,"Relação inválida: "+str(r))
        require(bool(r.get("type") and r.get("status") and r.get("provenance")),"Relação sem metadados")
        if s in E and t in E and r["type"] in RULES:
            require((E[s]["type"],E[t]["type"]) in RULES[r["type"]],"Domínio/alcance incompatível: "+str(r))
    sources=sorted(set(r["provenance"] for r in R if re.search(r"\.(html|json|js|md)(#.*)?$",r.get("provenance",""))))
    for url in sources:
        p=file_for(url)
        if p is False or (p is not None and not p.is_file()): warnings.append({"tipo":"fonte_local_ausente","url":url})
    technology={e["id"]:e for e in E.values() if e["type"]=="tecnologia"}
    require(set(profiles)==set(technology),"Cobertura de perfis divergente")
    for id,p in profiles.items():
        require(set(p.get("estados",{}))==set(KEYS),"Estados incompletos: "+id)
        require(all(x in STATES for x in p.get("estados",{}).values()),"Estado inválido: "+id)
        require(set(p.get("condicoes",{}))==set(KEYS),"Condições incompletas: "+id)
        if id in E and "implantacao_custos" in E[id]:
            require(E[id]["implantacao_custos"]==p,"Perfil duplicado divergente: "+id)
    caprels={(r["source"],r["target"]) for r in R if r["type"]=="capacidade_candidata"}
    for t in db["technologies"]:
        id="sol:python-ollama" if t["key"]=="python" else t["graph"]
        require(id in E,"Tecnologia/solução ausente: "+id)
        for c in t["capacidades"]:
            require(c in db["capabilities"] and (id,"cap:"+c) in caprels,"Capacidade sem relação tipada: "+id+"/"+c)
        p=file_for(t["lab_url"]);require(p is not False and p is not None and p.is_file(),"Laboratório ausente: "+t["lab_url"])
    hrefs={e["href"]:e["id"] for e in technology.values() if e.get("href")}
    rows=[]
    for p in sorted((ROOT/"fichas").glob("*.html")):
        href=p.relative_to(ROOT).as_posix(); raw=p.read_text(encoding="utf8")
        alias=href=="fichas/openclaw-tutorial-completo.html" and "formacao-individual-08.html" in raw and "location.replace" in raw
        id=hrefs.get(href,""); require(alias or bool(id),"Ficha sem entidade: "+href)
        page=Page();page.feed(raw); content=norm(" ".join(page.parts))
        found={k:any(word in content for word in words) for k,words in CRITERIA.items()}
        links=[u for u in page.links if urlsplit(u).scheme in ("https","http")]
        profile=profiles.get(id,{})
        rows.append({"pagina":href,"entidade":id or "alias:openclaw","tipo":"redirecionamento" if alias else "ficha",
            "perfil":profile.get("status","Não se aplica"),"campos_detectados":"; ".join(k for k,v in found.items() if v),
            "revisar_campos":"; ".join(k for k,v in found.items() if not v) if not alias else "",
            "links_externos":len(links),"estado_revisao":"alias" if alias else "revisao_documental_pendente"})
    missing=set(hrefs)-{r["pagina"] for r in rows}
    # Entidades tecnológicas podem ter URLs fora de fichas; somente fichas são exigidas aqui.
    require(not {x for x in missing if x.startswith("fichas/")},"Entidade com ficha ausente")
    out=ROOT/"auditoria"; out.mkdir(exist_ok=True)
    with (out/"inventario_fichas.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    summary={"escopo":"Validação de contratos, cobertura e indicadores de texto; não revisão factual",
        "paginas_fichas":len(rows),"fichas_canonicas":sum(r["tipo"]=="ficha" for r in rows),
        "aliases":sum(r["tipo"]=="redirecionamento" for r in rows),"entidades_tecnologicas":len(technology),
        "perfis":len(profiles),"perfis_pendentes":sum(p["status"]=="Pendente de curadoria" for p in profiles.values()),
        "relacoes":len(R),"relacoes_com_contrato_de_tipo":sum(r["type"] in RULES for r in R),
        "predicados_com_contrato":len(RULES),
        "predicados_sem_contrato":sorted(set(r["type"] for r in R)-set(RULES)),
        "relacoes_por_status":dict(Counter(r["status"] for r in R)),
        "fichas_com_indicadores_textuais_a_revisar":sum(bool(r["revisar_campos"]) for r in rows),
        "avisos":warnings,"erros":errors}
    (out/"resultado_conhecimento.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    return int(bool(errors))
if __name__=="__main__": raise SystemExit(main())

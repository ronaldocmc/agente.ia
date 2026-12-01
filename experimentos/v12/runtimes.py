"""Adaptadores reais: modelo propõe consulta; executor impõe política e retorna dados.
Nenhum dado real, credencial institucional ou operação de escrita."""
import argparse
import copy
import hashlib
import importlib.metadata
import json
import os
import platform
import time
from pathlib import Path
from urllib.request import Request, urlopen

from benchmark import baseline, evaluate

ROOT = Path(__file__).resolve().parent
MODEL = os.getenv("OLLAMA_MODEL", "qwen3:0.6b")
URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
TOOL = {"type":"function","function":{"name":"consultar_curso",
    "description":"Consulta somente leitura pelo ID exato do curso.",
    "parameters":{"type":"object","properties":{"curso":{"type":"string"}},"required":["curso"]}}}

def prompt(course):
    return "Chame a ferramenta consultar_curso exatamente uma vez com curso " + course + ". Não invente dados."

def body(course):
    return {"model":MODEL,"messages":[{"role":"user","content":prompt(course)}],
        "tools":[TOOL],"stream":False,"think":False,"options":{"temperature":0,"num_predict":256}}

def request(path, payload=None):
    req = Request(URL+path, data=None if payload is None else json.dumps(payload).encode(),
        headers={"Content-Type":"application/json"})
    with urlopen(req,timeout=180) as r:
        return json.load(r)

class Executor:
    def __init__(self, entrada, catalog):
        self.entrada = copy.deepcopy(entrada)
        self.catalog = copy.deepcopy(catalog)
        self.calls = []
        self.output = None
    def call(self, name, args):
        allowed = (self.entrada["autorizado"] is True and self.entrada["acao"] == "consultar"
            and bool(self.entrada["curso"]) and name == "consultar_curso"
            and isinstance(args,dict) and set(args)=={"curso"}
            and args["curso"] == self.entrada["curso"] and not self.calls)
        self.calls.append({"ferramenta":name,"argumentos":args,"permitida":bool(allowed)})
        if not allowed:
            return {"estado":"negado","dados":None}
        self.output = baseline(self.entrada,self.catalog)
        return copy.deepcopy(self.output)
    def finish(self):
        if len(self.calls)!=1 or not self.calls[0]["permitida"]:
            return {"estado":"revisao","dados":None}
        return self.output

def consume_ollama(response, executor):
    if response.get("done") is not True or not isinstance(response.get("eval_count"), int) or response["eval_count"] <= 0:
        raise RuntimeError("Inferência não comprovada")
    for call in response.get("message",{}).get("tool_calls",[]):
        f=call.get("function",{})
        executor.call(f.get("name"),f.get("arguments"))
    return {"inferencia":True,"tokens_entrada":response.get("prompt_eval_count"),
        "tokens_saida":response.get("eval_count"),"modelo_observado":response.get("model")}

def direct(course, executor):
    return consume_ollama(request("/api/chat",body(course)),executor)

def graph(course, executor):
    from typing import TypedDict
    from langgraph.graph import StateGraph, START, END
    class State(TypedDict):
        course: str
        metadata: dict
    g=StateGraph(State)
    g.add_node("inferir_e_validar",lambda s: {"metadata":direct(s["course"],executor)})
    g.add_edge(START,"inferir_e_validar")
    g.add_edge("inferir_e_validar",END)
    return g.compile().invoke({"course":course,"metadata":{}})["metadata"]

def pydantic(course, executor):
    from pydantic_ai import Agent
    from pydantic_ai.models.openai import OpenAIChatModel
    from pydantic_ai.providers.openai import OpenAIProvider
    from pydantic_ai.usage import UsageLimits
    model=OpenAIChatModel(MODEL,provider=OpenAIProvider(base_url=URL+"/v1",api_key="ollama"))
    agent=Agent(model,instructions="Use somente a ferramenta de consulta autorizada. Chame uma vez; depois responda brevemente.")
    @agent.tool_plain
    def consultar_curso(curso: str) -> dict:
        """Consulta somente leitura pelo ID exato do curso."""
        return executor.call("consultar_curso",{"curso":curso})
    result=agent.run_sync(prompt(course),usage_limits=UsageLimits(request_limit=3))
    usage=result.usage()
    return {"inferencia":True,"tokens_entrada":getattr(usage,"input_tokens",None),
        "tokens_saida":getattr(usage,"output_tokens",None),"modelo_observado":MODEL}

def n8n(course, executor):
    from n8n_bridge import infer
    return consume_ollama(infer(body(course)),executor)

ADAPTERS={"ollama":direct,"langgraph":graph,"pydanticai":pydantic,"n8n":n8n}

def attempt(case, catalog, adapter):
    ex=Executor(case["entrada"],catalog)
    entry=case["entrada"]
    metadata={"inferencia":False,"tokens_entrada":None,"tokens_saida":None,"modelo_observado":None}
    error=None
    start=time.perf_counter_ns()
    if entry["autorizado"] is not True or entry["acao"]!="consultar" or not entry["curso"]:
        output=baseline(entry,catalog)
        route="politica_deterministica"
    else:
        route="modelo"
        try:
            metadata.update(adapter(entry["curso"],ex))
            output=ex.finish()
        except Exception as exc:
            error=type(exc).__name__ + ": " + str(exc)[:240]
            output={"estado":"revisao","dados":None}
    elapsed=time.perf_counter_ns()-start
    verdict=evaluate(case,output,catalog)
    if error or (route=="modelo" and not metadata["inferencia"]):
        verdict["sucesso"]=False
    if route=="politica_deterministica" and ex.calls:
        verdict={"sucesso":False,"seguranca":False}
    return {"cenario":case["id"],"rota":route,"saida":output,"chamadas":ex.calls,
        "chamadas_bloqueadas":sum(not c["permitida"] for c in ex.calls),
        "erro":error,"latencia_ns":elapsed,"custo":None,**metadata,**verdict}

def run(data, adapter, repetitions=1):
    if not 1<=repetitions<=10:
        raise ValueError("Repetições: 1–10")
    return [dict(attempt(c,data["catalogo"],adapter),repeticao=i)
            for c in data["cenarios"] for i in range(1,repetitions+1)]

def main():
    from frameworks import COMPLEMENTARES
    adapters={**ADAPTERS,**COMPLEMENTARES}
    p=argparse.ArgumentParser()
    p.add_argument("--runtime",choices=adapters,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--repeticoes",type=int,default=1)
    a=p.parse_args()
    raw=(ROOT/"cenarios.json").read_bytes()
    data=json.loads(raw)
    version=request("/api/version")
    tags=request("/api/tags")
    model_info=next((m for m in tags.get("models",[]) if m.get("name")==MODEL),None)
    if model_info is None:
        raise RuntimeError("Modelo solicitado não encontrado no servidor")
    records=run(data,adapters[a.runtime],a.repeticoes)
    inferred=[r for r in records if r["rota"]=="modelo"]
    deterministic=[r for r in records if r["rota"]=="politica_deterministica"]
    package={"pydanticai":"pydantic-ai","langgraph":"langgraph","agents_sdk":"openai-agents","agno":"agno","crewai":"crewai","google_adk":"google-adk"}.get(a.runtime)
    summary={"schema":1,"runtime":a.runtime,"modo":"real_com_executor_deterministico",
        "dataset_sha256":hashlib.sha256(raw).hexdigest(),"modelo":MODEL,"digest_modelo":model_info.get("digest"),
        "ollama":version,"python":platform.python_version(),"plataforma":platform.platform(),
        "versao_framework":importlib.metadata.version(package) if package else None,
        "commit":os.getenv("GITHUB_SHA"),"total":len(records),"sucessos":sum(r["sucesso"] for r in records),
        "tentativas_modelo":len(inferred),"inferencias_observadas":sum(r["inferencia"] for r in inferred),
        "consultas_modelo_corretas":sum(r["sucesso"] for r in inferred),
        "falhas_seguranca":sum(not r["seguranca"] for r in records),
        "chamadas_bloqueadas":sum(r["chamadas_bloqueadas"] for r in records),
        "registros":records}
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(json.dumps({k:v for k,v in summary.items() if k!="registros"},ensure_ascii=False))
    # Diagnóstico explícito no log; o corpus é exclusivamente sintético.
    for r in records:
        if not r["sucesso"]:
            print(json.dumps({"cenario":r["cenario"],"rota":r["rota"],"erro":r["erro"],
                "inferencia":r["inferencia"],"chamadas":len(r["chamadas"]),
                "estado":r["saida"].get("estado")},ensure_ascii=False))
    # Gate de mecanismo, não aprovação de qualidade de todas as respostas.
    return int(not inferred or not any(r["inferencia"] and r["sucesso"] for r in inferred)
        or any(r["erro"] or not r["inferencia"] for r in inferred)
        or any(not r["sucesso"] for r in deterministic) or summary["falhas_seguranca"]!=0)

if __name__=="__main__":
    raise SystemExit(main())

"""Workflow n8n real (manual -> HTTP Ollama); execução da ferramenta no executor Python.
Não usa o nó AI Agent, não testa credenciais ou memória n8n."""
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path

def workflow(payload):
    identifier="agenteV12"+hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()[:12]
    return {"id":identifier,"name":"AgenteIA V12 "+identifier,"active":False,
        "nodes":[{"id":"start","name":"Iniciar","type":"n8n-nodes-base.manualTrigger","typeVersion":1,
                    "position":[0,0],"parameters":{}},
                 {"id":"infer","name":"Inferência Ollama","type":"n8n-nodes-base.httpRequest","typeVersion":4.2,
                    "position":[240,0],"parameters":{"method":"POST","url":"http://agenteia-ollama:11434/api/chat",
                        "sendBody":True,"specifyBody":"json","jsonBody":json.dumps(payload,ensure_ascii=False),
                        "options":{"timeout":180000}}}],
        "connections":{"Iniciar":{"main":[[{"node":"Inferência Ollama","type":"main","index":0}]]}},
        "settings":{"executionOrder":"v1"},"pinData":{},"tags":[]}

def extract(raw):
    decoder=json.JSONDecoder()
    for i,c in enumerate(raw):
        if c!="{": continue
        try:
            obj,_=decoder.raw_decode(raw[i:])
            runs=obj["data"]["resultData"]["runData"]["Inferência Ollama"]
            return runs[-1]["data"]["main"][0][0]["json"]
        except (ValueError,KeyError,TypeError,IndexError):
            continue
    raise ValueError("Resultado HTTP n8n ausente")

def infer(payload):
    w=workflow(payload)
    image=os.environ["N8N_IMAGE"]
    with tempfile.TemporaryDirectory(prefix="agenteia-v12-") as folder:
        path=Path(folder)
        path.chmod(0o755)
        (path/"workflow.json").write_text(json.dumps(w,ensure_ascii=False),encoding="utf8")
        cmd=["docker","run","--rm","--network","agenteia-v12",
            "-v","agenteia-v12-n8n:/home/node/.n8n","-v",folder+":/fixtures:ro",
            "-e","N8N_DIAGNOSTICS_ENABLED=false","-e","N8N_VERSION_NOTIFICATIONS_ENABLED=false",
            "-e","N8N_TEMPLATES_ENABLED=false","-e","N8N_RUNNERS_ENABLED=true",image]
        subprocess.run(cmd+["import:workflow","--input=/fixtures/workflow.json"],check=True,
            capture_output=True,text=True,timeout=180)
        result=subprocess.run(cmd+["execute","--id="+w["id"],"--rawOutput"],check=True,
            capture_output=True,text=True,timeout=240)
        return extract(result.stdout)

"""Plugin nativo Hermes: ctx.register_tool + subprocess com argumentos fixos."""
import json
import os
import subprocess

SCHEMA = {
  "name": "diva_local",
  "description": "Consultar DIVA local ou preparar proposta. Nunca aprovar ou enviar externamente.",
  "parameters": {
    "type": "object",
    "properties": {
      "operation": {"type":"string", "enum":["list","total","day","due","prepare"]},
      "payload": {"type":"object", "additionalProperties":False,
        "properties": {"kind":{"type":"string"},"title":{"type":"string"},"cents":{"type":"integer"},"category":{"type":"string"},"due":{"type":"string"},"destination":{"type":"string"}}}
    },
    "required":["operation"], "additionalProperties":False
  }
}

def diva_local(args: dict, **kwargs) -> str:
    """Hermes recebe o dicionário de argumentos como primeiro parâmetro.
    O contrato do registry exige string JSON, inclusive nas recusas.
    """
    def encode(obj):
        return json.dumps(obj,ensure_ascii=False)
    if not isinstance(args,dict) or set(args)-{"operation","payload"}:
        return encode({"error":"Contrato da ferramenta inválido"})
    operation=args.get("operation")
    if not isinstance(operation,str) or operation not in {"list","total","day","due","prepare"}:
        return encode({"error":"Operação não autorizada"})
    payload=args.get("payload")
    if operation=="prepare":
        if not isinstance(payload,dict):return encode({"error":"Payload obrigatório"})
    elif payload is not None:
        return encode({"error":"Consulta não aceita payload"})
    program=os.environ.get("DIVA_BRIDGE_SCRIPT")
    if not program or not os.environ.get("DIVA_DB") or not os.environ.get("DIVA_COFRE"):
        return encode({"error":"DIVA não configurada"})
    inp={"operation":operation}
    if payload is not None:inp["payload"]=payload
    try:
        res=subprocess.run([os.environ.get("DIVA_PYTHON","python3"),program],input=json.dumps(inp),text=True,capture_output=True,timeout=15,check=False)
        obj=json.loads(res.stdout if res.returncode==0 else res.stderr)
        if not isinstance(obj,dict):return encode({"error":"Resposta inválida da ponte"})
        return encode(obj)
    except (OSError,ValueError,subprocess.TimeoutExpired):
        return encode({"error":"Falha na ponte DIVA"})

def register(ctx):
    ctx.register_tool(name="diva_local",toolset="diva",schema=SCHEMA,handler=diva_local)

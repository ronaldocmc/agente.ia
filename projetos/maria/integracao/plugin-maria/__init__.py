"""Plugin Hermes: somente consultas autorizadas, sem comandos arbitrários."""
import json
import os
import subprocess
from pathlib import Path
SCHEMA={"name":"maria_read","description":"Consulta sintética do dia UTC ou memória Mar.IA.","parameters":{"type":"object","properties":{"op":{"type":"string","enum":["day","memory"]},"date":{"type":"string"},"query":{"type":"string"}},"required":["op"],"additionalProperties":False}}
def maria_read(args:dict,**kwargs)->str:
    def encode(x):return json.dumps(x,ensure_ascii=False)
    if not isinstance(args,dict):return encode({"ok":False,"error":"Contrato inválido"})
    op=args.get("op")
    keys={"day":{"op","date"},"memory":{"op","query"}}
    if not isinstance(op,str) or op not in keys or set(args)!=keys[op] or any(not isinstance(v,str) for v in args.values()):
        return encode({"ok":False,"error":"Operação recusada"})
    if os.getenv("MARIA_LAB_MODE")!="synthetic" or not os.getenv("MARIA_BRIDGE_SCRIPT") or not os.getenv("MARIA_DB"):
        return encode({"ok":False,"error":"Laboratório indisponível"})
    try:
        r=subprocess.run(["python3",os.environ["MARIA_BRIDGE_SCRIPT"]],input=encode(args),text=True,capture_output=True,timeout=15,check=True)
        result=json.loads(r.stdout)
        if not isinstance(result,dict):raise ValueError()
        return encode(result)
    except (OSError,ValueError,subprocess.SubprocessError):
        return encode({"ok":False,"error":"Falha na ponte"})
def register(ctx):
    ctx.register_tool(name="maria_read",toolset="maria",schema=SCHEMA,handler=maria_read)

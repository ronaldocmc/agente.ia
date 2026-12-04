"""Proxy de diagnóstico de metadados Ollama: somente laboratório sintético.
Não guarda prompts, argumentos, conteúdo, cabeçalhos de autorização ou respostas.
"""
import http.client
import json
import os
import uuid
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading

TRACE=Path(os.environ.get("DIVA_TRACE","/trace/events.jsonl"))
LOCK=threading.Lock()
GET={"/api/version","/api/tags","/api/ps","/v1/models"}
POST={"/api/chat","/api/generate","/api/show","/v1/chat/completions"}
def append(event):
    with LOCK,TRACE.open("a",encoding="utf8") as f:f.write(json.dumps(event,ensure_ascii=False)+"\n")
def names(tools):
    return [t["function"]["name"] for t in tools if isinstance(t,dict) and isinstance(t.get("function"),dict) and isinstance(t["function"].get("name"),str)]
def response_names(obj):
    if not isinstance(obj,dict):return []
    rows=[]
    if isinstance(obj.get("message"),dict):rows.append(obj["message"])
    for c in obj.get("choices",[]):
        if isinstance(c,dict):
            for k in ("delta","message"):
                if isinstance(c.get(k),dict):rows.append(c[k])
    return [n for row in rows for n in names(row.get("tool_calls") or [])]
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):self.forward("GET")
    def do_POST(self):self.forward("POST")
    def forward(self,method):
        if self.path not in (GET if method=="GET" else POST):
            self.send_error(404);return
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<=n<=8_000_000:raise ValueError("request_limit")
            raw=self.rfile.read(n) if n else None
            body=json.loads(raw) if raw else {}
            if not isinstance(body,dict):raise ValueError("body")
        except (ValueError,TypeError):
            self.send_error(400);return
        rid=str(uuid.uuid4())
        event={"id":rid,"event":"request","endpoint":self.path,"model":body.get("model"),"tools":names(body.get("tools") or []),"stream":body.get("stream")}
        append(event)
        con=http.client.HTTPConnection("agenteia-ollama",11434,timeout=360)
        observed=[];status=None;error=None;started=False
        try:
            con.request(method,self.path,body=raw,headers={"Content-Type":"application/json"})
            r=con.getresponse();status=r.status
            self.send_response(status)
            self.send_header("Content-Type",r.getheader("Content-Type","application/json"))
            self.send_header("Connection","close");self.end_headers();started=True
            # Linhas JSON/NDJSON/SSE são encaminhadas intactas; HTTP/1.0 encerra a resposta.
            for line in iter(r.readline,b""):
                candidate=line.strip()
                if candidate.startswith(b"data:"):candidate=candidate[5:].strip()
                try:observed.extend(response_names(json.loads(candidate)))
                except (ValueError,TypeError,AttributeError):pass
                self.wfile.write(line);self.wfile.flush()
        except (OSError,http.client.HTTPException) as exc:
            error=type(exc).__name__
            if not started:self.send_error(502)
        finally:
            con.close();self.close_connection=True
            append({"id":rid,"event":"response","status":status,"tool_names":observed,"error":error})
if __name__=="__main__":ThreadingHTTPServer(("0.0.0.0",11434),Handler).serve_forever()

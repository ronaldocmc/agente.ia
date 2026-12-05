"""Isolated synthetic single-operation service for Hermes acceptance."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from bridge import query
ALLOWED={"op":"day","date":"2026-12-05"}
class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            n=int(self.headers.get("Content-Length","0"))
            if self.path!="/query" or not 0<n<=4096:raise ValueError()
            request=json.loads(self.rfile.read(n))
            if request!=ALLOWED:raise ValueError()
            result=query("/state/core.db",request)
            with Path("/receipts/calls.jsonl").open("a",encoding="utf8") as f:
                f.write(json.dumps(request)+"\n")
            response={"ok":True,"result":result}
            status=200
        except (ValueError,TypeError,KeyError,OSError):
            response={"ok":False,"error":"Recusado"}
            status=400
        data=json.dumps(response,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)
if __name__=="__main__":HTTPServer(("0.0.0.0",8080),Handler).serve_forever()

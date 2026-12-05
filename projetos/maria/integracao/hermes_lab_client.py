"""Fixed internal endpoint, no model-controlled URL."""
import json
import sys
import urllib.request
def main():
    raw=sys.stdin.read(4097)
    if len(raw)>4096:raise ValueError()
    request=urllib.request.Request("http://maria-bridge:8080/query",data=raw.encode(),headers={"Content-Type":"application/json"},method="POST")
    with urllib.request.urlopen(request,timeout=10) as response:
        print(json.dumps(json.loads(response.read(65536)),ensure_ascii=False))
if __name__=="__main__":main()

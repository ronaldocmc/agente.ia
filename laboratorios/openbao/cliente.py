"""Cliente didático local: nunca imprime credenciais."""
import os,sys,json
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from urllib.parse import quote,urlsplit
address=os.environ.get("BAO_ADDR","http://127.0.0.1:8200").rstrip("/")
parsed=urlsplit(address)
if parsed.scheme!="https" and not (parsed.scheme=="http" and parsed.hostname in {"localhost","127.0.0.1","::1"}): raise SystemExit("Exigir HTTPS fora de loopback")
path=quote(sys.argv[1],safe="/")
if any(p in {"",".",".."} for p in sys.argv[1].split("/")): raise SystemExit("Caminho inválido")
req=Request(address+"/v1/secret/data/"+path,headers={"X-Vault-Token":os.environ["BAO_TOKEN"]})
try:
    with urlopen(req,timeout=5) as response:
        data=json.load(response)
        print(json.dumps({"status":response.status,"secret_present":bool(data.get("data",{}).get("data"))}))
except HTTPError as e: print(json.dumps({"status":e.code}));sys.exit(1)
except URLError: print('{"status":"unavailable"}');sys.exit(1)

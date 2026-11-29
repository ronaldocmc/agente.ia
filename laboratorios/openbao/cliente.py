"""Cliente didático local: nunca imprime credenciais."""
import os,sys,json
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError,URLError
from urllib.parse import quote,urlsplit
address=os.environ.get("BAO_ADDR","http://127.0.0.1:8200").rstrip("/")
parsed=urlsplit(address)
if parsed.scheme!="https" and not (parsed.scheme=="http" and parsed.hostname in {"localhost","127.0.0.1","::1"}): raise SystemExit("Exigir HTTPS fora de loopback")
if not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in ("","/"):
    raise SystemExit("Endereço do cofre inválido")
if len(sys.argv)!=2: raise SystemExit("Uso: cliente.py caminho")
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl): return None
opener=build_opener(NoRedirect())
path=quote(sys.argv[1],safe="/")
if any(p in {"",".",".."} for p in sys.argv[1].split("/")): raise SystemExit("Caminho inválido")
req=Request(address+"/v1/secret/data/"+path,headers={"X-Vault-Token":os.environ["BAO_TOKEN"]})
try:
    with opener.open(req,timeout=5) as response:
        data=json.load(response)
        print(json.dumps({"status":response.status,"secret_present":bool(data.get("data",{}).get("data"))}))
except HTTPError as e: print(json.dumps({"status":e.code}));sys.exit(1)
except URLError: print('{"status":"unavailable"}');sys.exit(1)

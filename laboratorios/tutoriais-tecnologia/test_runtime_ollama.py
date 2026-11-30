"""Inferência local efetiva; tool calling é uma verificação separada."""
import json,os,unittest
from urllib.request import Request,urlopen
from core import consultar_curso
from ollama_cursos import conversar, TOOL
MODEL=os.environ.get("OLLAMA_MODEL","qwen3:0.6b")
def request(messages,tools=None):
    body={"model":MODEL,"messages":messages,"stream":False,"think":False,"options":{"temperature":0,"num_predict":256}}
    if tools is not None: body["tools"]=tools
    with urlopen(Request("http://127.0.0.1:11434/api/chat",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"}),timeout=180) as r: return json.load(r)
class TestOllama(unittest.TestCase):
    def test_inferencia(self):
        response=request([{"role":"user","content":"Responda apenas OK."}])
        self.assertTrue(response.get("done"))
        self.assertGreater(response.get("eval_count",0),0)
        self.assertTrue(response["message"]["content"].strip())
        print("Inferência local observada:",response.get("model"),response.get("eval_count"))
    def test_tool_call(self):
        result=conversar("Use obrigatoriamente consultar_curso com curso C001 antes de responder.",lambda m:request(m,[TOOL]))
        self.assertTrue(any(c["nome"]=="consultar_curso" and c["resultado"]==consultar_curso("C001") for c in result["chamadas"]),result)
        self.assertEqual(result["estado"],"respondido")
        print("Tool calling local observado; conteúdo final não certificado.")
if __name__=="__main__": unittest.main()

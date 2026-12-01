"""Interoperabilidade de processo real: SDK MCP externo -> Uvicorn -> API existente.
Executar separadamente com dependências do backend e mcp==1.30.0."""
import asyncio
import json
import os
import secrets
import socket
import subprocess
import sys
import unittest
from pathlib import Path
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parents[2]

class ExternalMCP(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        from mcp import ClientSession
        from mcp.client.streamable_http import streamablehttp_client
        self.ClientSession=ClientSession
        self.transport=streamablehttp_client
        self.token=secrets.token_hex(24)
        with socket.socket() as s:
            s.bind(("127.0.0.1",0))
            port=s.getsockname()[1]
        self.url=f"http://127.0.0.1:{port}"
        self.process=subprocess.Popen([sys.executable,"-m","uvicorn","app:app","--host","127.0.0.1","--port",str(port)],
            cwd=ROOT/"backend/agentia",env={**os.environ,"AGENTE_ACCESS_TOKEN":self.token},
            stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        self.addCleanup(self.stop)
        for _ in range(60):
            try:
                await asyncio.to_thread(self.health)
                break
            except OSError:
                if self.process.poll() is not None: raise RuntimeError("Uvicorn encerrou")
                await asyncio.sleep(0.1)
        else: raise RuntimeError("Uvicorn indisponível")
    def health(self):
        with urlopen(self.url+"/health",timeout=1) as r: return json.load(r)
    def stop(self):
        self.process.terminate()
        try: self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait(timeout=5)
    async def test_external_sdk(self):
        async with asyncio.timeout(25):
            async with self.transport(self.url+"/mcp",headers={"Authorization":"Bearer "+self.token}) as (read,write,_):
                async with self.ClientSession(read,write) as client:
                    info=await client.initialize()
                    self.assertEqual(info.serverInfo.name,"agentia-cursos")
                    tools=await client.list_tools()
                    self.assertEqual({t.name for t in tools.tools},{"listar_cursos","consultar_vagas","consultar_regulamento","simular_inscricao"})
                    r=await client.call_tool("consultar_vagas",{"id":"C02"})
                    self.assertFalse(r.isError)
                    self.assertEqual(json.loads(r.content[0].text)["vagas"],15)
                    bad=await client.call_tool("consultar_vagas",{"id":"C99"})
                    self.assertTrue(bad.isError)
                    unknown=await client.call_tool("exec",{})
                    self.assertTrue(unknown.isError)
                    preview=await client.call_tool("simular_inscricao",{"id":"C02"})
                    self.assertFalse(json.loads(preview.content[0].text)["registrado"])
    async def test_http_auth(self):
        import httpx
        async with httpx.AsyncClient() as c:
            response=await c.post(self.url+"/mcp",json={"jsonrpc":"2.0","id":1,"method":"tools/list"},
                headers={"Accept":"application/json, text/event-stream"})
            self.assertEqual(response.status_code,401)
            response=await c.post(self.url+"/mcp",json={"jsonrpc":"2.0","id":1,"method":"tools/list"},
                headers={"Authorization":"Bearer "+self.token,"Origin":"https://invalid.example",
                "Accept":"application/json, text/event-stream"})
            self.assertEqual(response.status_code,403)

if __name__=="__main__":
    unittest.main()

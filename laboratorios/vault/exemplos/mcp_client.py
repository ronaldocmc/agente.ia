"""Cliente MCP de referência, sem LLM e sem credenciais."""
import asyncio
import json
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ALLOWED = {"AUTHORIZED", "DENIED", "UNAVAILABLE"}

async def consultar_mcp():
    params = StdioServerParameters(command=sys.executable,
        args=[str(Path(__file__).with_name("mcp_server.py").resolve())])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            if {tool.name for tool in tools.tools} != {"consultar_servico"}:
                raise RuntimeError("Contrato de ferramentas inesperado")
            schema = tools.tools[0].inputSchema
            if schema.get("properties") or schema.get("required"):
                raise RuntimeError("A ferramenta não deve aceitar parâmetros")
            result = await session.call_tool("consultar_servico", {})
            if result.isError:
                raise RuntimeError("Falha na ferramenta MCP")
            data = result.structuredContent
            if data is None and len(result.content) == 1 and result.content[0].type == "text":
                data = json.loads(result.content[0].text)
            if not isinstance(data, dict) or set(data) != {"status"} or data["status"] not in ALLOWED:
                raise RuntimeError("Resposta fora do contrato")
            return {"status": data["status"]}

if __name__ == "__main__":
    print(json.dumps(asyncio.run(consultar_mcp())))

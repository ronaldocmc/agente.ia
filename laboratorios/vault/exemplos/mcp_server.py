"""Servidor MCP local didático. Não recebe tokens nem caminhos do Vault."""
from mcp.server.fastmcp import FastMCP
from client import consultar_status

mcp = FastMCP("Agente.IA Vault Lab")

@mcp.tool()
def consultar_servico() -> dict[str, str]:
    """Consulta o serviço sintético fixo; retorna somente seu estado."""
    return consultar_status()

if __name__ == "__main__":
    mcp.run(transport="stdio")

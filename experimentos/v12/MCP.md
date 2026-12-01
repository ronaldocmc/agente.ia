# INC11 — Interoperabilidade MCP
Cliente externo do SDK Python, comunicação HTTP real com processo Uvicorn do backend existente. Autenticação descartável, inicialização, descoberta, consulta, simulação sem escrita, ferramenta desconhecida, código inválido, ausência de autorização e origem não autorizada. Não requer LLM. Catálogo existente do backend é diferente do corpus comum; não comparar as métricas como se fossem o mesmo experimento.
 
Executar: `python -m pip install -r backend/agentia/requirements.txt mcp==1.30.0` e `python experimentos/v12/mcp_http_integration.py -v`. O servidor usa loopback e token aleatório por teste. Subset stateless JSON de MCP; não representa conformidade integral, OAuth, autenticação individual, TLS ou implantação. Aguardando CI.

## Evidência observada
[CI PR #17](https://github.com/ronaldocmc/agente.ia/actions/runs/46566727291), job 142367439487, head 155be6ec8b899216d213d04796f52a4fd3555fc7. Dois testes externos aprovados: SDK via transporte Streamable HTTP real e rejeição de acesso/origem. Fila de 175 perfis pendentes gerada. E4 apenas para a integração demonstrada; não certifica segurança de produção. A aprovação ocorreu na branch do PR, antes do merge.

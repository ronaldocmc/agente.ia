# INC11 — Interoperabilidade MCP
Cliente externo do SDK Python, comunicação HTTP real com processo Uvicorn do backend existente. Autenticação descartável, inicialização, descoberta, consulta, simulação sem escrita, ferramenta desconhecida, código inválido, ausência de autorização e origem não autorizada. Não requer LLM. Catálogo existente do backend é diferente do corpus comum; não comparar as métricas como se fossem o mesmo experimento.
 
Executar: `python -m pip install -r backend/agentia/requirements.txt mcp==1.30.0` e `python experimentos/v12/mcp_http_integration.py -v`. O servidor usa loopback e token aleatório por teste. Subset stateless JSON de MCP; não representa conformidade integral, OAuth, autenticação individual, TLS ou implantação. Aguardando CI.

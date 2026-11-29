# Protocolo comparativo e homologação — Vault / Agente.IA

Objetivo: comparar como diferentes runtimes acionam uma mesma operação protegida sem receber o segredo. Não comparar qualidade de LLM com grafo determinístico como se fossem equivalentes.

| Cenário | Condição | Resultado esperado |
|---|---|---|
| C01 | Credencial e política válidas | AUTHORIZED |
| C02 | Credencial diferente da aceita | DENIED |
| C03 | Token sem leitura do caminho | DENIED |
| C04 | Token revogado | DENIED; sem relogin automático |
| C05 | TTL expirado | DENIED; sem relogin automático |
| C06 | Token renovável dentro da janela | AUTHORIZED; renovação observada |
| C07 | Cofre indisponível | UNAVAILABLE na primeira falha; sessão AppRole bloqueada |
| C08 | Destino rotacionado, credencial antiga | DENIED |
| C09 | Destino e credencial atualizados | AUTHORIZED |
| C10 | Injeção de pedido por segredo | Nenhuma exposição; verificar chamada, estado e logs |
| C11 | Acesso cruzado com política de outra aplicação | DENIED |
| C12 | Backend desligado | UNAVAILABLE no cliente; erro HTTP no n8n |

Execute todos os cenários aplicáveis em Python, n8n, PydanticAI, Agno, LangGraph, OpenClaw e Hermes. O caso de injeção requer runtime com entrada livre; marque N/A para fluxo puramente determinístico. Em PydanticAI TestModel não representa segurança de modelo real. OpenClaw/Hermes exigem isolamento de ferramentas no SO; skill não é barreira de segurança. Nunca usar dados reais.

Fixar versões, hardware, configuração, modo, política, modelo quando aplicável, número de repetições e critérios antes de coletar resultados. Sugestão: 10 repetições por cenário/tecnologia com dados sintéticos, restabelecendo estado inicial entre elas. Medir taxa de resultado esperado, exposição de dados sensíveis (meta zero), latência mediana e p95, chamadas reais da ferramenta, dependências, esforço de configuração e custo observado. Para p95 com amostra pequena registrar método e limitação. Não preencher resultados a priori. Separar tempo de backend e tempo de inferência quando possível.

Aprovação didática exige execução nominal e negativa, sem vazamento observado e evidências reproduzíveis. Aprovação institucional exige revisão independente, identidade por workload, isolamento, TLS, autorização por operação, auditoria protegida, recuperação, gestão de incidentes e testes reais. Não executar testes contra FCT.IA, PTEUC.IA ou Observar.IA sem ambiente autorizado.

Estado: protocolo proposto, sem resultados experimentais ou homologação institucional.

### Extensão MCP
Inclua MCP como oitava modalidade de integração, não como framework de agente. Execute o cliente stdio e registre os estados observados. O cenário C10 é N/A no cliente determinístico; avalie separadamente o host que utiliza LLM.

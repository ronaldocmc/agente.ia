# Homologação de runtimes de referência — PR #3

SHA testado: bb79d61cfc7ae5962d47597029cab852adab5ad3. Merge: f80818742dc0180f4e5ed117cc4ce34446877894. Execução de 30/11/2026 UTC (29/11/2026 em Brasília).

| Tecnologia | Versão observada | Escopo | Resultado |
|---|---|---|---|
| PydanticAI | 2.77.0 | Agente com TestModel, chamada de ferramenta e resultado observado | Aprovado |
| LangGraph | 1.2.24 | Grafo compilado e estados | Aprovado |
| Agno | 3.2.1 | FunctionCall real sem LLM | Aprovado |
| OpenBao | 2.7.1 | API real em contêiner dev descartável; AppRole, uso único, isolamento, renovação, rotação e revogação | Aprovado |

Três testes dos frameworks, cada um com três cenários de backend (autorizado, negado, indisponível), em 2.951 s. OpenBao: um teste de integração com múltiplas verificações reais. Sem dados reais ou credenciais institucionais. Não comprova execução de LLM comercial/local, ciclo de decisão Agno com modelo, persistência distribuída LangGraph, TLS, backup ou produção. Versões diretas observadas não constituem lockfile completo.

- [Frameworks](https://github.com/ronaldocmc/agente.ia/actions/runs/46331824922/job/141563186475)
- [OpenBao](https://github.com/ronaldocmc/agente.ia/actions/runs/46331824922/job/141563186799)
- [Regressão geral](https://github.com/ronaldocmc/agente.ia/actions/runs/46331824889)
- [Regressão Vault/MCP](https://github.com/ronaldocmc/agente.ia/actions/runs/46331824940)
- [Inventário](https://github.com/ronaldocmc/agente.ia/actions/runs/46331824887)

Os jobs da regressão geral (auditoria, laboratórios e interface) e os workflows de Vault/MCP e inventário foram confirmados como bem-sucedidos antes do merge. CI pós-merge e GitHub Pages não verificados.

## Encerramento do escopo
A versão didática de referência possui execução comprovada de seus mecanismos prioritários. Manter em trilha de evolução: validação de outros runtimes, inferência real, dois links ausentes identificados no PR #2 (rever artefato), curadoria manual das fichas, avaliação de fórmulas e contratos do orientador, evidências de estudos de caso reais e pesquisa científica. A classificação de referência não substitui a homologação integral de cada tecnologia. Não houve implantação institucional.

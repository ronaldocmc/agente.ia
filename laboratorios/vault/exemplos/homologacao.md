# Registro de homologação didática

Estado: **backend Python e integração MCP aprovados no escopo didático** (PR #2, SHA 7cd7a3c, merge ba328742). Consulte [evidências](../../../auditoria/EVIDENCIAS_2026-11-29.md).

| Grupo | Critério | Evidência |
|---|---|---|
| Backend Python | 16/16 aprovados | [Execução CI](https://github.com/ronaldocmc/agente.ia/actions/runs/46330434602/job/141558757907) |
| MCP | 4/4 aprovados, SDK 1.30.0, stdio real e backend sintético | [Execução CI](https://github.com/ronaldocmc/agente.ia/actions/runs/46330434602/job/141558757543) |
| OpenBao | AppRole, isolamento, renovação, rotação e revogação reais em dev descartável | [Aprovado](https://github.com/ronaldocmc/agente.ia/actions/runs/46331824922/job/141563186799) |
| Frameworks | PydanticAI TestModel, LangGraph determinístico e Agno FunctionCall; três cenários por runtime | [Aprovados no escopo](https://github.com/ronaldocmc/agente.ia/actions/runs/46331824922/job/141563186475); outros runtimes/LLMs pendentes |
| Isolamento | Revisão do SO, rede e permissões | Pendente |
| Recuperação | Restauração e indisponibilidade controlada | Pendente |
| Institucional | Responsáveis e aprovação formal | Pendente |

O resultado CI não comprova segurança de produção. Consulte PROTOCOLO.md para cenários experimentais e resultados.csv para coleta. Não registre segredos ou conteúdo sensível nos relatórios.

[Relatório PR #3](../../../auditoria/EVIDENCIAS_RUNTIMES.md).

# Acompanhamento V1.2
- PR #13: fundamentos, matriz de evidências e baseline sintético; cinco execuções de CI aprovadas antes do merge. Merge 1131e4ae7ffe8731b2851b08ea774ce86190365c. INC03: mecanismo inicial homologado; revisão documental dos registros continua. INC10: corpus estruturado de desenvolvimento e baseline homologados; conjunto independente pendente. INC01/INC12: iniciados.
- INC04/INC05: adaptadores Python, n8n HTTP, LangGraph e PydanticAI para Ollama e executor comum. PR #14 homologado (48/48 casos, 16 inferências observadas; 12 testes) e incorporado em e0487b1ee80f7228d61198d5005e8e5e31bd5d72. Escopo e limites em auditoria/EVIDENCIAS_RUNTIMES_V12.md. Nó nativo AI Agent do n8n ainda pendente.
- INC02 e demais incrementos: planejados.

- INC05 complementar: adaptadores Agno, CrewAI, OpenAI Agents SDK e Google ADK em desenvolvimento; execução real pendente de CI. O INC05 integral e a curadoria continuam abertos.

- PR #15, primeira execução: Google ADK e CrewAI 12/12, Agents SDK 11/12 (B03 sem chamada de ferramenta), Agno 8/12 por dependência openai ausente. Correção de dependência e diagnóstico em andamento. Merge bloqueado até nova homologação. Ver experimentos/v12/FRAMEWORKS.md.

- PR #15: sete workflows aprovados após correção; Agno, Google ADK e CrewAI 12/12, Agents SDK 11/12 (B01 sem ferramenta). Merge 2707528f3c9ba71bd1dc2179001cdfb8b77def7a. INC05: oito adaptadores reais incluindo Python e n8n HTTP homologados no escopo atual; avaliação comparativa independente e mecanismos adicionais pendentes.
- INC04: integração n8n AI Agent nativa em implementação, ainda sem evidência real. INC06–09 e INC11 pendentes.

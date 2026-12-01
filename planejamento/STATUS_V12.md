# Acompanhamento V1.2
- PR #13: fundamentos, matriz de evidências e baseline sintético; cinco execuções de CI aprovadas antes do merge. Merge 1131e4ae7ffe8731b2851b08ea774ce86190365c. INC03: mecanismo inicial homologado; revisão documental dos registros continua. INC10: corpus estruturado de desenvolvimento e baseline homologados; conjunto independente pendente. INC01/INC12: iniciados.
- INC04/INC05: adaptadores Python, n8n HTTP, LangGraph e PydanticAI para Ollama e executor comum. PR #14 homologado (48/48 casos, 16 inferências observadas; 12 testes) e incorporado em e0487b1ee80f7228d61198d5005e8e5e31bd5d72. Escopo e limites em auditoria/EVIDENCIAS_RUNTIMES_V12.md. Nó nativo AI Agent do n8n ainda pendente.
- INC02 e demais incrementos: planejados.

- INC05 complementar: adaptadores Agno, CrewAI, OpenAI Agents SDK e Google ADK em desenvolvimento; execução real pendente de CI. O INC05 integral e a curadoria continuam abertos.

- PR #15, primeira execução: Google ADK e CrewAI 12/12, Agents SDK 11/12 (B03 sem chamada de ferramenta), Agno 8/12 por dependência openai ausente. Correção de dependência e diagnóstico em andamento. Merge bloqueado até nova homologação. Ver experimentos/v12/FRAMEWORKS.md.

- PR #15: sete workflows aprovados após correção; Agno, Google ADK e CrewAI 12/12, Agents SDK 11/12 (B01 sem ferramenta). Merge 2707528f3c9ba71bd1dc2179001cdfb8b77def7a. INC05: oito adaptadores reais incluindo Python e n8n HTTP homologados no escopo atual; avaliação comparativa independente e mecanismos adicionais pendentes.
- INC04: integração n8n AI Agent nativa em implementação, ainda sem evidência real. INC06–09 e INC11 pendentes.

- PR #16: oito workflows aprovados; AI Agent nativo 11/12, 3/4 consultas com observação válida, 17 testes aprovados. Merge b877d8d7b56af72f653eaa52cf5a2367556ff9d7. INC04 homologado no escopo experimental. Limites em N8N_NATIVE.md.
- Próxima rodada: bancada local de comparação/importação (INC12), cliente MCP externo por HTTP (INC11), sondas isoladas OpenClaw/Hermes (INC06/07), protocolo verificável para Paperclip/OpenBot/Grok Bot (INC08/09), fila de curadoria derivada da matriz (INC02). Todos aguardam homologação; protocolos não são evidência de execução funcional.

- PR #17 primeira execução: MCP externo por HTTP e autenticação aprovados (2 testes); fila de 175 perfis gerada. Sondas OpenClaw e Hermes falharam, respectivamente por contexto efetivo de 4096 tokens e permissões do s6. Correções submetidas; nova CI pendente. Validação funcional da bancada via Playwright adicionada.

- PR #17 segunda execução: 9/11 workflows aprovados, incluindo MCP e regressões de todos os frameworks. Chromium não instalado: Playwright 1.52.0 incompatível com runner Ubuntu 26.04 ([CI](https://github.com/ronaldocmc/agente.ia/actions/runs/46567274845)); fixado runner Ubuntu 24.04, mesma versão Playwright. OpenClaw falhou no bootstrap atômico de workspace e Hermes rejeitou UID incorreto; corrigida propriedade do diretório sintético por runtime e exigida evidência HTTP de inferência. Nova rodada pendente.

- PR #17 terceira execução: Chromium em Ubuntu 24.04 aprovado, com teste funcional da bancada (baseline 60/60, importação, exportação, rejeição de inconsistências, aviso de datasets e limpeza). [CI](https://github.com/ronaldocmc/agente.ia/actions/runs/46568234899). MCP novamente aprovado, fila 175. Hermes iniciou e rejeitou janela 32768 (mínimo 64000); OpenClaw em execução na consulta. Entrega independente de bancada/MCP, sem sondas de plataforma, submetida para revisão. INC06/07 não homologados, INC08/09 somente protocolo; execução remota de agentes na bancada e curadoria manual continuam pendentes. Não publicar release V1.2 como finalizada.

## Consolidação posterior
- PR #18 integrado em 14826eb283e5ec3caf173d9d4991c263af99a43a: bancada Chromium e MCP HTTP. PR #20 integrado em e3ca8d800f1e039c08f13856c785714b5b83e323: Paperclip determinístico, 4/4 heartbeats, 5/5 demandas. PR #22 integrado em e2179754928178270b701efe7cdcc0b38ef01b27: cliente OpenBot supervisionado, cinco contratos fictícios aprovados; execução real pendente.
- PR #24 integrado em 897f1f508b4e8bfba64bcbddb4241185dd8d0e20: matriz e registro de resultados, cinco workflows aprovados. Evidências E4 de escopo limitado para OpenClaw/Hermes/Paperclip, sem afirmar aprovação integral ou código integrado das variantes em PRs abertos.
- PR #23 NL-v1: oráculo 72/72, modelo 0.8B 63/72, 60/60 inferências, seis violações de segurança experimental, condição reprovada. Modelo 4B não consolidado no momento do registro. PR #23 ainda aberto. Resultados observados adicionados à bancada, aguardando teste Chromium e CI. Curadoria factual, regressões, revisão independente e release final pendentes.

- NL-v1 concluído: 4B 54/72, 60/60 inferências, três falhas de segurança em pedido misto; ambos LLM reprovados. PR #25 anterior: Chromium aprovado, regressão Agents SDK B02 (MaxTurnsExceeded). Atualização da bancada com todos os resultados observados submetida. A release final permanece bloqueada pela avaliação, estabilidade, curadoria e experimentos não executados.

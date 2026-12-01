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

- PR #18 integrado (14826eb283e5ec3caf173d9d4991c263af99a43a), 10/10 workflows aprovados antes do merge. Bancada estática, MCP HTTP e fila de curadoria entregues. INC12: execução baseline/importação/exportação; servidor de execução remota não implementado. INC11: subset HTTP homologado; segurança e conformidade integral pendentes.
- PR #17 quarta rodada: Hermes 0.23.5 com Qwen3.5 0.8B e 64K aprovado em sonda de skill; OpenClaw realizou inferência real, mas não recuperou marcador (skill descoberta, recusa final). Evidências em PLATAFORMAS.md. Nova branch baseada na main pós-PR #18 isola sondas e aplica validação estrita; ainda aguarda execução. Não confundir sonda de skill com homologação completa de plataforma.

- PR #19 quinta rodada: OpenClaw aprovado em resposta final estrita (job 142379792527); Hermes timeout 300 s apesar de HTTP 200 (job 142379792096). Nove outros workflows aprovados. Reteste Hermes com condição anteriormente aprovada e timeout de 480 s, sem aceitar execução parcial como sucesso. Evidências históricas preservadas; E4 restrito a uma sonda por plataforma, não homologação integral.

- PR #19 sexta rodada: OpenClaw segunda sonda aprovada (leitura nativa e resposta final exata); Hermes repetiu timeout em loop skill_manage. Correção de limite de iterações e skill somente leitura submetida; E4 permanece escopo restrito de uma sonda Hermes anterior, duas OpenClaw. PR #20: Process Adapter real aprovado em 4/4 heartbeats e 5/5 demandas, decisão humana pendente; integrado em e3ca8d800f1e039c08f13856c785714b5b83e323. Não confundir trabalhadores determinísticos com agentes LLM.

- PR #19 sétima rodada: ambos OpenClaw e Hermes aprovados com resposta final exata e HTTP 200. OpenClaw 56,05 s, Hermes 53,15 s. Nove workflows aprovados; fundamentos do push falhou por fonte local Paperclip ausente na branch, corrigida com cópia idêntica da main. Regressão pendente. Não declarar homologação integral de todas as capacidades.

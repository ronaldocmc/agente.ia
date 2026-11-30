# Auditoria editorial dos 13 tutoriais individuais — EV02

Referência: commit 2e39351bc9f534b74e2abe50def6cf13924699ea. Inspeção estática dos HTMLs, não comprovação da correção técnica ou execução real. Contagem de figuras considera tags figure; diagramas em outros formatos não são contados. O checklist considerado é o componente compartilhado tg-checklist; outros mecanismos podem existir.

| Atividade | CSS/JS compartilhados | Figuras | Blocos pre | Checklist compartilhado | Enunciado individual | Ação proposta |
|---|---|---:|---:|---|---|---|
| 01 n8n | Sim | 9 | 4 | Não | Sim | Revisar checklist sem duplicar mecanismos |
| 02 n8n + Ollama | Sim | 0 | 5 | Sim | Sim | Ampliar arquitetura e roteiro visual |
| 03 OpenAI Agents SDK | Sim | 0 | 9 | Sim | Sim | Ampliar arquitetura e contratos |
| 04 Google ADK | Sim | 0 | 9 | Sim | Sim | Ampliar sessões, execução e arquitetura |
| 05 LangGraph | Sim | 0 | 7 | Sim | Sim | Ilustrar estados, nós e transições |
| 06 CrewAI | Sim | 0 | 8 | Sim | Sim | Ilustrar agentes, tarefas e equipe |
| 07 Hermes | Sim | 25 | 24 | Não | Sim | Preservar tutorial ilustrado; revisar checklist |
| 08 OpenClaw | Sim | 32 | 27 | Não | Sim | Referência editorial; preservar |
| 09 Grok Bot | Sim | 0 | 2 | Sim | Sim | Revisar roteiro e arquitetura |
| 10 Python + Ollama | Sim | 0 | 8 | Sim | Sim | Ilustrar fluxo e fronteiras |
| 11 Agno | Sim | 0 | 15 | Não | Não | Revisar padrão visual, checklist e entrega |
| 12 OpenBot | CSS ausente; JS presente | 0 | 5 | Não | Não | Prioridade: layout, comandos, índice e entrega |
| 13 Paperclip | Sim | 3 | 8 | Sim | Sim | Manutenção; interface validada no PR #4 |

## Critérios de revisão
Preservar URLs, IDs, comandos, materiais, referências e escopo de cada tecnologia. Separar evidências observadas de resultados esperados. Verificar fundamentos, arquitetura, instalação, configuração, primeira execução, projeto, segurança, testes e entrega. Incluir diagramas somente quando explicam o mecanismo e não inventar telas ou APIs. Validar navegação e interface desktop/mobile em CI. Ausência de tag ou componente não prova ausência de conteúdo; revisar antes de alterar.

Prioridade sugerida: OpenBot e Agno; depois atividades 02–06, 09 e 10; finalmente verificar checklists em 01, 07 e 08. A auditoria é o início de EV02, não a conclusão da revisão dos tutoriais.

## Fechamento editorial EV02

- PR #4: Paperclip, tutorial e 12 práticas, testes aprovados.
- PR #6: Agno, 13 práticas, e OpenBot, tutorial e baseline, testes aprovados.
- Incremento final: atividades 02–06, 09 e 10 recebem diagramas autorais específicos e protocolos de evidências; atividades 01, 07 e 08 preservam seus tutoriais ilustrados e recebem checklist de entrega. Todos os 13 tutoriais passam a integrar o smoke test, com verificação de âncoras principais, checklist e componentes novos conforme o caso.

O fechamento editorial depende da aprovação da CI neste incremento. Este escopo não certifica equivalência integral de profundidade, tradução, todos os laboratórios complementares, compatibilidade de versões, precisão técnica de cada exemplo ou execução real de todos os runtimes. Melhorias futuras seguem EV03–EV06 e manutenção orientada por evidências de uso.

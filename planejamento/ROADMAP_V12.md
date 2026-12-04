# Agente.IA — Roadmap evolutivo (30/11/2026)
Base imutável: v1.1.0, commit 682d4ab4b20146b89ba3137ba2d88c13768dc80f. Preservar URLs, dados e simuladores. V1.2 é experimentação e homologação funcional, não implantação institucional.
 
| ID | Incremento | Versão | Prioridade | Estado inicial |
|---|---|---|---|---|
| INC01 | Consolidação documental e técnica | V1.2 | Alta | Em implementação neste PR |
| INC02 | Curadoria dos perfis pendentes | V1.2 | Alta | Planejado |
| INC03 | Níveis de evidência | V1.2 | Alta | Em implementação neste PR |
| INC04 | n8n + Ollama real | V1.2 | Crítica | Planejado |
| INC05 | Frameworks com LLM real | V1.2 | Crítica | Planejado |
| INC06 | OpenClaw funcional | V1.2 | Crítica | Planejado |
| INC07 | Hermes funcional | V1.2 | Crítica | Planejado |
| INC08 | Paperclip funcional | V1.2 | Alta | Planejado |
| INC09 | OpenBot e Grok Bot | V1.2 | Alta | Planejado |
| INC10 | Benchmark de referência | V1.2 | Alta | Em implementação neste PR |
| INC11 | Interoperabilidade MCP | V1.2 | Alta | Planejado |
| INC12 | Ambiente experimental | V1.2 | Alta | Planejado |
| INC13 | Validação semântica | V1.3 | Alta | Planejado |
| INC14 | GraphRAG | V1.3 | Alta | Planejado |
| INC15 | Assistente de Engenharia | V1.3 | Alta | Planejado |
| INC16 | Segundo Cérebro | V1.3 | Alta | Planejado |
| INC17 | Fábrica de Skills | V1.3 | Alta | Planejado |
| INC18 | Voz e multimodalidade | V1.3 | Alta | Planejado |
| INC19 | Agentes persistentes | V1.3 | Alta | Planejado |
| INC20 | Contexto e observabilidade | V1.3 | Alta | Planejado |
| INC21 | Segurança e Vault | V1.4 | Crítica | Planejado |
| INC22 | Backend e PostgreSQL | V1.4 | Alta | Planejado |
| INC23 | Autenticação e autorização | V1.4 | Crítica | Planejado |
| INC24 | Ambientes isolados | V1.4 | Crítica | Planejado |
| INC25 | Aprendizagem e turmas | V1.4 | Alta | Planejado |
| INC26 | Painel docente | V1.4 | Alta | Planejado |
| INC27 | Estudos de caso | V2.0 | Alta | Planejado |
| INC28 | Interface e navegação | V2.0 | Alta | Planejado |
| INC29 | Avaliação científica | V2.0 | Alta | Planejado |
| INC30 | Homologação consolidada | V2.0 | Crítica | Planejado |

## Gates da V1.2
- INC01–03: documentação reconciliada, inventário de todos os perfis canônicos, fonte e limite por evidência; curadoria manual não é inferida da CI.
- INC04–09: instalação não basta; registrar versão, configuração, inferência (real/controlada/ausente), ferramenta, resultado observado e testes negativos por runtime. OpenBot/Grok Bot: revisão de licença/conta e protocolo autorizado; não declarar sucesso se não executado.
- INC10: corpus sintético versionado, baseline determinístico, avaliação de contrato e segurança; reservar conjunto independente antes de ajuste de prompts.
- INC11: cliente externo e transporte MCP efetivos, testes de autorização e interoperabilidade.
- INC12: configurar, executar, comparar, exportar resultados com proveniência; separar simulado de real, não misturar custos ou latências de ambientes distintos.
- Release: CI aprovada no mesmo SHA, revisão de segurança, limites publicados; resultados negativos e indisponíveis são registrados, não convertidos em aprovação. Não publicar nova tag automaticamente neste incremento.
- Antes de qualquer execução real: dados sintéticos, ferramentas somente leitura, credenciais de laboratório, isolamento e autorização. Implantação multiusuário depende de INC21–24.

## Projeto integrador Mar.IA
A [Mar.IA — Personal Intelligence System](../projetos/maria/MARIA_PERSONAL_INTELLIGENCE.md) aplica os incrementos INC13–20 em uma jornada pessoal sintética e os INC21–24 como pré-requisitos de operação com dados reais. Roadmap MA01–MA10 complementar; sem substituir os critérios da V1.2.

DIVA permanece estudo de caso independente, com agenda de avaliação própria em [pesquisa](../estudos/diva/pesquisa/PROTOCOLO.md).

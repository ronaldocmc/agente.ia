# Agente.IA V1.1 — Consolidação didática e técnico-científica

Evolução da release v1.0.0, preservada. Escopo de entrega: plataforma didática de referência, seleção tecnológica explicável e experimentação reproduzível no escopo testado.

## Entregas
- Menu reorganizado, base de conhecimento em destaque, 13 tutoriais individuais com padrão editorial compartilhado, laboratórios e checklists.
- 223 fichas canônicas e um alias; inventário automatizado e perfis de implantação para todas as entidades tecnológicas, com 175 perfis ainda pendentes de curadoria.
- 492 nós e 679 arestas no grafo; 609 entidades e 2375 relações semânticas; 2297 relações com contratos de domínio/alcance (30 predicados). Validação estrutural, não certificação factual.
- Orientador integrado: requisitos obrigatórios/desejáveis, restrições, capacidades candidatas, fontes, explicação e exportação JSON. Baseline anterior preservado.
- Instrumentos científicos QP1–QP4, rubrica, formulários vazios e contratos de coleta; nenhum resultado com participantes.
- Testes complementares: OpenAI Agents SDK, Google ADK e CrewAI com modelos controlados; n8n determinístico real; Ollama com inferência e tool calling real; OpenClaw, Hermes, Paperclip e OpenBot com testes limitados à instalação/CLI; baseline Paperclip. PydanticAI, LangGraph, Agno, OpenBao e MCP mantêm os testes de referência.

## Limites e continuidade
Dez tecnologias com mecanismos de execução testados, quatro com verificação de instalação/CLI e uma (Grok Bot) com protocolo supervisionado. Não implica homologação funcional completa, inferência comercial, segurança de produção, validação científica ou revisão externa de todas as fichas. OpenClaw, Hermes, Paperclip, OpenBot e Grok Bot exigem experimentação funcional em ambientes autorizados. A revisão documental, avaliação conceitual das relações, integração n8n/Ollama e experimentação científica são atividades de evolução, não resultados desta release. Não houve implantação institucional.

## Referências
- [V1.0](https://github.com/ronaldocmc/agente.ia/releases/tag/v1.0.0)
- [Curadoria prioritária](https://github.com/ronaldocmc/agente.ia/blob/main/auditoria/CURADORIA_PRIORITARIA_V11.md)
- [Runtimes PR #10 e plataformas PR #11](https://github.com/ronaldocmc/agente.ia/blob/main/auditoria/EVIDENCIAS_RUNTIMES_V11.md)
- [Instrumentos científicos](https://github.com/ronaldocmc/agente.ia/blob/main/pesquisa/INSTRUMENTOS_V11.md)
- [Orientador](https://ronaldocmc.github.io/agente.ia/orientador-aprendizagem.html#decisao-contrato)

A publicação requer os sete workflows de homologação e deploy aprovados no SHA final, verificação HTTP e tag imutável. O resultado efetivo é registrado automaticamente ao publicar.


## Registro de fechamento
A primeira homologação final (SHA d908b3b7b1602dfb4186ef6f39ae541256470ecf) aprovou os sete workflows e a verificação HTTP. A publicação falhou exclusivamente por divergência no nome do arquivo temporário das notas. Corrigida a automação; a publicação permanece condicionada à nova homologação integral do SHA final. Nenhuma funcionalidade foi modificada.

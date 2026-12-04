# Agente.IA — Plataforma de Aprendizagem Progressiva sobre Agentes de IA

## Pesquisa

Consulte [Framework e pesquisa](framework-pesquisa.html) e [Protocolo de pesquisa](PESQUISA_AGENTEIA.md). A plataforma materializa a proposta técnico-metodológica; a avaliação científica ainda está em planejamento.

## Abrir
Abra `index.html`; para usar busca, rode um servidor HTTP local, por exemplo `python -m http.server 8000` e acesse `http://localhost:8000/`.

A navegação é temática, com os grupos Comece aqui, Fundamentos e arquitetura, Tecnologias e ferramentas, Laboratórios e práticas, Estudos de caso, Ensino e referências, Formação aprofundada e Catálogo por categoria.

O histórico das edições está isolado em `HISTORICO_EDITORIAL.md`. Nomes de arquivos legados foram mantidos para não quebrar URLs, e não indicam versões separadas da Wiki.

## Ampliação temática: Grok Bot e Segundo Cérebro
Novas páginas: `grok-bot.html`, `agentes-construtores.html`, `segundo-cerebro.html`, `laboratorio-grok.html`, com ficha `fichas/grok-bot.html`. O grafo e menu foram integrados; nenhuma referência de versão editorial aparece nos novos títulos do menu.
Laboratório: `laboratorios/segundo_cerebro_exemplo/`, testes: `python -m pytest -q` (4 aprovados com dados sintéticos). Plataformas reais não foram executadas.

## Consolidação e homologação
Consulte [Qualidade dos laboratórios](qualidade-laboratorios.html#homologacao-consolidada), [Auditoria automatizada](auditoria/README.md), [Trilha Vault](laboratorios/vault/index.html) e [Registro de versão](VERSAO_CONSOLIDADA.md). A versão V1.0 é a referência didática, com aprovação de testes no escopo registrado; não constitui aprovação de todos os runtimes ou avaliação científica concluída.

[Notas da versão V1.0](RELEASE_V1.0.md) · [Releases oficiais](https://github.com/ronaldocmc/agente.ia/releases).

## V1.1 — consolidação
[Notas da versão V1.1](RELEASE_V1.1.md) · [Evidências dos runtimes](auditoria/EVIDENCIAS_RUNTIMES_V11.md) · [Instrumentos científicos](pesquisa/INSTRUMENTOS_V11.md). A [release v1.1.0](https://github.com/ronaldocmc/agente.ia/releases/tag/v1.1.0) está publicada. Consulte os limites e evidências registrados. A V1.0 permanece preservada.

## V1.2 — desenvolvimento experimental
[Bancada de experimentação](agenteia-experimentos.html) · [Resultados observados](agenteia-experimentos.html#evidencias-observadas) · [Registro de evidências](auditoria/RESULTADOS_EXPERIMENTAIS_V12.md) · [Roadmap](planejamento/ROADMAP_V12.md). A V1.2 ainda não é uma release final. Integrações comprovadas em branches experimentais, falhas de qualidade e testes de contrato são distinguidos no registro. Nenhuma execução em ambiente institucional é pressuposta.

## Mar.IA — projeto integrador
[Personal Intelligence System](projetos/maria.html) · [Especificação e roadmap](projetos/maria/MARIA_PERSONAL_INTELLIGENCE.md). Evolução da assistente pessoal com arquitetura modular e supervisão. Capacidades propostas não equivalem a execução homologada.

## DIVA — pesquisa científica
[Estudo de caso](estudos/assistente-pessoal.html) · [Pesquisa e experimentação](estudos/diva-pesquisa.html). Artefato separado da Mar.IA, com contratos e implementações anteriores preservados.

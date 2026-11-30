# Agente.IA V1.0 — Engenharia de Agentes de Inteligência Artificial

Versão inicial de referência didática. Conhecer, selecionar, construir, avaliar e aplicar.

## Entregas
- Plataforma integrada de formação, catálogo tecnológico, seleção por requisitos, percursos progressivos, simuladores e estudos de caso.
- Grafo e base semântica sincronizados: 490 nós, 677 relações, 607 entidades semânticas, 2.366 relações semânticas e 565 registros de pesquisa (inventário confirmado na auditoria anterior).
- 224 fichas inventariadas; 12 práticas OpenBao e 16 laboratórios Vault, com integração MCP e implantação independente de referência.
- Índice de arquivos OpenBot: corrige os dois links apontados na auditoria anterior. Verificação estrita de links passa a ser obrigatória.
- Automação de auditoria, testes de laboratório, interface e runtimes externos.

## Evidências verificadas antes do fechamento
- [Homologação geral na main — 84ab7f2](https://github.com/ronaldocmc/agente.ia/actions/runs/46332003549)
- [Vault/MCP na main](https://github.com/ronaldocmc/agente.ia/actions/runs/46332003616)
- [Runtimes e OpenBao na main](https://github.com/ronaldocmc/agente.ia/actions/runs/46332003611)
- [Inventário na main](https://github.com/ronaldocmc/agente.ia/actions/runs/46332003569)
- [Deploy Pages na main](https://github.com/ronaldocmc/agente.ia/actions/runs/46332003931)
- [Relatório PR #2](auditoria/EVIDENCIAS_2026-11-29.md): 14 grupos locais, 16 testes Vault Python, 4 MCP, 36 páginas em desktop/mobile.
- [Relatório PR #3](auditoria/EVIDENCIAS_RUNTIMES.md): PydanticAI TestModel, LangGraph determinístico, Agno FunctionCall e OpenBao real descartável.

## Critério de lançamento
A automação de release exige aprovação dos cinco workflows acima para o mesmo SHA final da main, incluindo auditoria estrita e deploy Pages, além da resposta HTTP e marcadores da página de qualidade e do índice OpenBot publicados. O registro da execução final é acrescentado às notas da release. A tag v1.0.0 aponta para o SHA aprovado.

## Limites e evolução
A versão é de referência didática: não certifica todos os 224 itens, todos os runtimes, inferência real, segurança de produção, conformidade ou eficácia educacional. Os 200 indicadores heurísticos de fichas exigem revisão manual; a avaliação de fórmulas, contratos do orientador, integrações externas restantes, implantação institucional e pesquisa científica seguem como evolução. Nenhum segredo institucional foi utilizado.

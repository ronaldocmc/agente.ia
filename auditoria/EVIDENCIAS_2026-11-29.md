# Evidências de homologação didática — 29/11/2026 (Brasília)

Aprovação confirmada no Pull Request #2, SHA `7cd7a3cfe2d1c96670bf9b88c474e439d08434a5`, incorporado à main pelo merge `ba328742e880eac1959276f7156473e17f60c260`. Execuções de 30/11/2026 UTC, 29/11/2026 em Brasília. Evidências dizem respeito ao PR testado; não presumem reexecução posterior na main.

| Verificação | Resultado observado | Evidência |
|---|---|---|
| Auditoria estrutural | 0 erros bloqueantes; 812 páginas HTML, 224 fichas, 38 arquivos JS | [Job auditoria](https://github.com/ronaldocmc/agente.ia/actions/runs/46330434601/job/141558757663) |
| Laboratórios locais | 14/14 grupos aprovados | [Job laboratorios](https://github.com/ronaldocmc/agente.ia/actions/runs/46330434601/job/141558757811) |
| Interface | 36 páginas em 1280 e 390 px; 72 verificações de página | [Job interface](https://github.com/ronaldocmc/agente.ia/actions/runs/46330434601/job/141558757470) |
| Vault Python | 16/16 testes, 0.513 s no job dedicado | [Job testes](https://github.com/ronaldocmc/agente.ia/actions/runs/46330434602/job/141558757907) |
| MCP | 4/4 testes, 2.891 s, SDK mcp==1.30.0 | [Job mcp-integracao](https://github.com/ronaldocmc/agente.ia/actions/runs/46330434602/job/141558757543) |
| Inventário do conhecimento | Workflow concluído com sucesso | [Execução](https://github.com/ronaldocmc/agente.ia/actions/runs/46330434618) |

MCP: servidor FastMCP e cliente MCP reais por stdio, listagem e chamada da ferramenta fixa, backend HTTP didático com dados sintéticos. Casos: autorizado, negado, falha do provedor, backend desligado. Não houve acesso ao OpenBao institucional, teste de LLM real ou teste de segurança de produção.

Auditoria: 490 nós, 677 relações, 607 entidades semânticas, 2366 relações semânticas, 565 registros de pesquisa. Dois links internos ausentes não bloqueantes; 200 fichas com indicadores de revisão por títulos. Esses números não provam erros de conteúdo. Revisar o artefato auditoria-estatica na execução 46330434601; não declarar todos os links válidos nem a curadoria concluída.

## Limites e próximos portões
- A execução de CI do PR não confirma o deploy do GitHub Pages ou os checks do merge.
- Testes reais dos demais frameworks, OpenBao, isolamento de produção, backup/recuperação e validação científica continuam separados.
- Não houve uso de segredos reais ou alteração de infraestrutura institucional.

Registro baseado nos logs e estados dos jobs consultados; os artefatos originais permanecem no GitHub Actions segundo sua política de retenção.

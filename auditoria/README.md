# Auditoria e homologação da versão consolidada

## Execução reproduzível
Na raiz do repositório, Python 3.11+ e Node 22:
```sh
python auditoria/validar_plataforma.py
python -m pip install pytest
python laboratorios/validar_laboratorios.py
```
Auditoria gera auditoria/resultado.json (contagens, erros bloqueantes, links ausentes, fichas e avisos). Use --strict-links para tornar todos os links internos HTML ausentes bloqueantes. A cobertura de fichas por títulos é uma heurística: não confirma licença, custos, qualidade ou atualidade.

Para os testes de interface:
```sh
python -m pip install playwright
python -m playwright install chromium
python auditoria/testar_interface.py
```
O smoke test abre páginas prioritárias em duas larguras e exercita o orientador e 96 combinações simuladas da bancada Vault. Não comprova cálculos de todos os simuladores, acessibilidade integral, integrações reais ou segurança de produção. As versões de bibliotecas devem ser registradas para reprodução.

Para Vault/MCP, consulte ../laboratorios/vault/exemplos/README.md. A automação GitHub Actions executa as três famílias de testes. Aprovado significa apenas o escopo de execução do relatório e o commit correspondente. Não substitua as evidências históricas por resultados não executados.

## Evidências e estado
- Evidência histórica de 14/11/2026: 14 grupos, 62 verificações locais/simuladas registradas em laboratorios/resultado_validacao_local.json.
- Vault Python: 16/16 aprovados; MCP: 4/4 aprovados no PR #2. Consulte [evidências de 29/11/2026](EVIDENCIAS_2026-11-29.md).
- Verificação estrutural da extensão Vault: 490 nós, 677 relações, 607 entidades semânticas, 2366 relações semânticas e 565 registros de pesquisa.
- Runtimes externos, OpenBao real, GitHub Pages publicado e avaliação científica: requerem comprovação independente.

## Portões
A versão técnica somente será homologada quando auditoria, execução local e smoke tests estiverem aprovados para o mesmo commit, com falhas críticas resolvidas. Revisão semântica e tecnológica, testes reais dos frameworks, implantação institucional e pesquisa educacional são portões separados.

A auditoria do PR #2 passou sem erros bloqueantes e registrou dois links internos ausentes e 200 fichas com indicadores heurísticos de revisão. A revisão manual continua pendente.

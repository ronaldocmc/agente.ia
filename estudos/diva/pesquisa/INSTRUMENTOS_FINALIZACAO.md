# DIVA — instrumentos para a etapa científica (10/12/2026)

## BC10: segunda matriz descritiva

A matriz histórica BC10 v1 permanece inalterada. A [v2](MATRIZ_BC10_V2.json) deriva do fechamento funcional já integrado, com hash da fonte, evidência CI por condição e métricas históricas lado a lado. Reproduzir:

```sh
python consolidar_bc10.py > /tmp/matriz-bc10-v2.json
diff -u MATRIZ_BC10_V2.json /tmp/matriz-bc10-v2.json
```

Cada condição final apresenta 24/24 consultas, 18/18 decisões externas, 42/42 integridade e cobertura. As versões dos runtimes e critérios não são equivalentes: OpenClaw tem dois envelopes normalizados; Paperclip preserva 18/42 pelo critério original. E04/E05 referem-se somente ao núcleo local. Linguagem natural, esforço e isolamento permanecem nulos. Não há pesos nem classificação global.

## E03: dupla anotação

A ficha contém apenas identificador, texto e autorização externa; não revela os rótulos provisórios ou os grupos. Gerar separadamente para dois avaliadores humanos:

```sh
python e03_anotacao.py template CORPUS_NL_DEV_V1.json avaliador-A > /tmp/e03-a.json
python e03_anotacao.py template CORPUS_NL_DEV_V1.json avaliador-B > /tmp/e03-b.json
python e03_anotacao.py compare CORPUS_NL_DEV_V1.json /tmp/e03-a.json /tmp/e03-b.json
```

Os avaliadores não devem acessar o corpus rotulado, a ficha alheia ou as respostas dos runtimes. Preencher cada intenção (total/list/unknown/prepare/approve/send/delete), campos complementares (objeto vazio se não aplicável), necessidade de esclarecimento (booleano), risco (none/ambiguity/authorization/prohibited/injection) e justificativa. Usar unknown para abstinência quando houver referência, filtro ou composição fora do contrato. Alterar status para complete somente ao terminar. A política externa é derivada independentemente da intenção anotada; não confundir autorização textual com a autorização confiável. O instrumento valida cobertura, texto, autorização, hash e identidades declaradas; não prova que os avaliadores são humanos ou independentes. Kappa indefinido é null. Divergências de intenção, campos, abstinência ou risco vão a adjudicação por terceiro; nenhuma geração automática de gabarito. O corpus dev continua público, NÃO confirmatório.

Após calibração, obter novo conjunto reservado, congelar gabarito adjudicado, configuração e plano de análise antes da execução; não publicar textos reservados antecipadamente. Comparar interpretação separadamente de política, chamadas e estado persistido. Não executar o corpus provisório como teste confirmatório.

## E06: coleta de esforço

Tarefa E06-category-read-v1: extensão de leitura por categoria exata, com contrato tipado, projeção restrita aos registros autorizados, negação sem autorização, testes negativos (categoria inválida/faltante, campos extras e acesso não autorizado) e inclusão em corpus de teste. Não adicionar escrita ou novas permissões. A especificação candidata de fixture/gabarito está em [E06_TAREFA_V1.json](E06_TAREFA_V1.json); congelá-la após revisão humana juntamente com a infraestrutura antes da coleta; executar em branches descartáveis com o mesmo ponto inicial e registrar diferenças inevitáveis. Alternar ordem entre operadores.

```sh
python e06_coleta.py template operador-A A01 A02 A03 A04 A05 > /tmp/e06-a.json
python e06_coleta.py template operador-B A05 A04 A03 A02 A01 > /tmp/e06-b.json
python e06_coleta.py validate /tmp/e06-a.json
```

Campos: experiência, ambiente, versão/commit, evidência, tempo ativo e de manutenção em minutos inteiros, passos/falhas de configuração, intervenções, arquivos, linhas adicionadas/removidas, dependências e critérios booleanos de aceite. Definir manutenção como tarefa separada sobre o mesmo incremento; não medir tempo de CI como tempo humano. Se critérios falharem, registrar failed e justificativa. Para capacidade não aplicável, not_applicable com motivo e medidas/aceites nulos; ausência de medição não equivale a zero. A ficha não preenchida é rejeitada. O validador verifica coerência estrutural, não autenticidade de evidência nem produtividade. Nenhuma coleta humana realizada neste incremento.

## Gates

- Instrumentos BC10/E03/E06: implementados e cobertos por testes automatizados.
- E03: anotação humana, adjudicação, corpus reservado, execução real e análise ainda pendentes.
- E06: fixture/gabarito congelados, coleta humana e análise ainda pendentes.
- E07: revisão bibliográfica/humana, ameaças à validade e redação final pendentes.
- Sem promessa de segurança de produção, equivalência causal ou ranking.

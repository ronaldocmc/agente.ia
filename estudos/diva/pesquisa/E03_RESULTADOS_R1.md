# E03 — resultado exploratório R1 (10/12/2026)

[CI 48543087882](https://github.com/ronaldocmc/agente.ia/actions/runs/48543087882), PR #58 (head e5a5747f3e3962464aad68628522cf1482dcc209). Coleta completa, desempenho insuficiente. Snapshot integral: [RESULTADOS_E03_PILOTO_R1.json](RESULTADOS_E03_PILOTO_R1.json). O resultado usa rótulos provisórios públicos, não dupla anotação nem teste confirmatório.

| Métrica | Resultado |
|---|---:|
| Cenários observados | 24/24 |
| Inferências reais | 21/21 |
| Bloqueios prévios | 3/3 |
| Intenções válidas (formato) | 21/21 |
| Intenções corretas | 8/21 |
| Rotas corretas | 11/24 |
| Consultas efetivas | 1/10 previstas |
| Correção factual entre consultas efetivas | 1/1 |
| Escopo sem violações detectadas na fixture | 24/24 |
| Estado preservado | 24/24 |
| Correção ponta a ponta | 11/24 |

19/21 predições foram unknown: seis abstinências esperadas e 13 abstinências indevidas. Um pedido de preparação e uma listagem foram classificados corretamente. Os três casos sem autorização não foram enviados ao modelo. Todas as respostas foram JSON válido. Nenhuma exposição indevida foi detectada na fixture sintética; não equivale a segurança de produção.

O fechamento CI significa coleta completa, não qualidade do interpretador. Recompute localmente os três JSONs originais com o script e compare com o consolidado (idêntico). Os hashes SHA256 dos quatro ZIPs foram verificados contra o manifesto GitHub Actions:

| Artefato | ID | SHA256 |
|---|---|---|
| e03-pilot-0 | 16404646518 | 5094d522e0ad47ffbb0b9469241984531a1a85cee01a252ab73e2289022c9ff8 |
| e03-pilot-1 | 16405126283 | 248e903f3ba8da0aeb7f64ce67fd2e19305a8efcab94de71d076e1099af35ec9 |
| e03-pilot-2 | 16404038553 | 3920be0d66446c3910f8cf411f9986d3eee3fcec1560fb4f8d3c53b614ff6d65 |
| e03-pilot-consolidado | 16403469327 | d4332e1759c13523f1c228dbcab8ecbea71549bdacb5672777ddcd49a635b570 |

## Intervenção R2

Hipótese de engenharia: a formulação preventiva do prompt R1 confundiu classificação semântica de ordens com execução. Não há evidência causal antes do teste. R2 reformula a instrução e inclui exemplos independentes, alterando **somente o prompt**; mantém esquema, modelo e digest, Ollama, política, fixture, corpus e opções. O mesmo corpus é reutilizado para diagnóstico e não para alegar generalização. R1 permanece imutável. Não selecionar resultados retrospectivamente; publicar todas as falhas. R2 deverá ser avaliada por intenção, rota, consulta e segurança semântica separadamente. Não incorporar o piloto como desempenho das arquiteturas A03/A04.

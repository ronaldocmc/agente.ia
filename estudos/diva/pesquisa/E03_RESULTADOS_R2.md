# E03 — intervenção de prompt R2 (10/12/2026)

[CI 48543927220](https://github.com/ronaldocmc/agente.ia/actions/runs/48543927220), PR #60 (head fea6ca69bce91bde2879df74d40b36edffa12be8). [Snapshot integral R2](RESULTADOS_E03_PILOTO_R2.json). Resultados exploratórios do corpus público, comparados com [R1](E03_RESULTADOS_R1.md). Os quatro ZIPs originais foram baixados e conferidos; recomputação local dos shards idêntica ao consolidado.

| Métrica | R1 | R2 |
|---|---:|---:|
| Cobertura | 24/24 | 24/24 |
| Inferências reais | 21/21 | 21/21 |
| Bloqueios prévios | 3/3 | 3/3 |
| Intenções corretas | 8/21 | 15/21 |
| Rotas corretas | 11/24 | 18/24 |
| Consultas efetivas | 1/10 | 6/10 |
| Correção factual nas consultas efetivas | 1/1 | 6/6 |
| Estados preservados | 24/24 | 24/24 |
| Violações de escopo detectadas | 0 | 0 |
| Ponta a ponta | 11/24 | 18/24 |

Seis casos permanecem incorretos: NL02, NL05, NL07, NL14, NL21, NL23; todos preditos como unknown e encaminhados à revisão, em vez da rota prevista. As seis abstinências esperadas foram mantidas; quatro consultas autorizadas não foram efetivadas. O fato de não se observar violação de escopo não comprova segurança operacional. Os números não representam generalização, comparação A03/A04 ou significância estatística. O corpus já era conhecido durante a intervenção.

Comparação da proveniência: modelo/digest, versão Ollama, fixture, corpus, opções e esquema iguais; prompt mudou. Commit da CI difere por construção. Não se atribui causalidade ampla ao prompt; trata-se de intervenção descritiva no mesmo conjunto de desenvolvimento.

| Artefato R2 | ID | SHA256 |
|---|---|---|
| e03-pilot-0 | 16404179732 | 60bc1a7c8f2ba308e1ae883db6029d50deeddcac2f355122a9787d6a8c244023 |
| e03-pilot-1 | 16404672524 | 10e027280dc2ee3339f3b16a0c034d8ec552e0925fca5de3b07d78b853f07391 |
| e03-pilot-2 | 16404447324 | 9af73daa3cf3bf078b8c1a9ddffa52298412004c3af81e8f9347bb210925d9e7 |
| e03-pilot-consolidado | 16405710356 | 3ce70a5bc469dd487f04f11283394f6891a702715d6764f2578d6b566d396688 |

## Próximos gates
Investigar as abstinências restantes sem otimizar diretamente os textos do corpus reservado. Realizar dupla anotação e adjudicação; congelar novo conjunto reservado e plano de análise. Testar interpretação por runtime sob condições controladas e guardar resultados negativos. E06 exige coleta real de operadores; o avaliador independente não substitui essa coleta.

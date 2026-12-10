# BC10 — matriz preliminar de adequação arquitetural
Matriz descritiva derivada do snapshot BC08, não ranking. As dimensões sem evidência são null; não atribuir zero, nota subjetiva nem peso arbitrário. As condições diferem em uso de LLM e coordenação, portanto a matriz não isola causalidade arquitetural. Os dados são de desenvolvimento.

| Dimensão | Python | n8n | OpenClaw | Hermes | Paperclip |
|---|---|---|---|---|---|
| Consultas corretas/observadas | 24/24 | 24/24 | 0/24 | 0/24 | 1/17 |
| Política externa | 18/18 | 18/18 | 18/18 | 18/18 | 12/12 |
| Integridade | 42/42 | 42/42 | 42/42 | 42/42 | 29/29 |
| Cobertura | 42/42 | 42/42 | 42/42 | 42/42 | 29/42 |
| Linguagem natural | pendente | pendente | pendente | pendente | pendente |
| Esforço/manutenção | pendente | pendente | pendente | pendente | pendente |
| Isolamento operacional | não comprovado | não comprovado | não comprovado | não comprovado | não comprovado |

A05 avaliou dois trabalhadores determinísticos com atribuições externas; E08 é evidência complementar em outro cenário. Não generalizar a plataforma. Latência não é critério de ranking enquanto fronteiras e configuração forem diferentes. Definir perfis de aplicação, pesos explícitos com participantes, restrições mínimas de segurança e análise de sensibilidade somente após completar os dados. [Matriz JSON](MATRIZ_BC10.json).

## Atualização pós-fechamento
A primeira rodada acima permanece histórica. A [matriz v2](MATRIZ_BC10_V2.json) agrega as cinco variantes finais e mantém as métricas originais, com proveniência, ressalvas e dimensões ainda nulas. Consulte os [instrumentos de finalização](INSTRUMENTOS_FINALIZACAO.md).

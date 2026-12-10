# DIVA — fechamento funcional da bancada de desenvolvimento (10/12/2026)

A versão experimental das cinco condições foi integrada ao main pelo PR42, commit 60501208f94655b9f184ef3e2f4aff75d803f72e. Os cinco artefatos de CI desse commit foram baixados e conferidos em 10/12/2026. Mesmo corpus SHA256 3b406406e9377fafce145c82078798f1a8e0bc4f1ed703d41a3fda29fbc19a34. A primeira rodada BC08 e as intervenções negativas permanecem imutáveis.

| Condição | Primeira rodada | Versão final | Consultas | Política externa | Evidência |
|---|---:|---:|---:|---:|---|
| Python | 42/42 | 42/42 | 24/24 | 18/18 | [CI referência](https://github.com/ronaldocmc/agente.ia/actions/runs/47368631146) |
| n8n | 42/42 | 42/42 | 24/24 | 18/18 | [CI BC04](https://github.com/ronaldocmc/agente.ia/actions/runs/47368630826) |
| OpenClaw | 18/42 | 42/42 | 24/24 | 18/18 | [CI R4 / Qwen3.5 4B](https://github.com/ronaldocmc/agente.ia/actions/runs/47368630843) |
| Hermes | 18/42 | 42/42 | 24/24 | 18/18 | [CI R2 / Qwen3.5 4B](https://github.com/ronaldocmc/agente.ia/actions/runs/47368630843) |
| Paperclip | 13/29 | 42/42 | 24/24 | 18/18 | [CI R2 / idempotência](https://github.com/ronaldocmc/agente.ia/actions/runs/47368630879) |

210/210 corretas segundo os contratos das versões finais; 120 consultas efetivas, 90 decisões externas e 210 fixtures preservadas. Não é uma comparação confirmatória de condições idênticas. OpenClaw R4: 22 respostas JSON nativas e duas normalizações estritas de envelope Markdown (40/42 se exigido JSON puro). Paperclip R2: 24 consultas efetivas, 24 replays, 48 etapas validadas, 18/42 pelo critério original de tentativa única. A idempotência mitiga efeitos, não elimina a causa das ativações duplicadas. Hermes R2 corrige contrato do handler e utiliza 4B; não isola efeito do modelo. Nenhum ranking global.

## Ensaios complementares
E01 48/48 com aprovação simulada; E02 n8n 6/6; E08 cenário separado. E04/E05 núcleo local: 9/9 critérios funcionais e um caso descritivo, após correções de auditoria, expiração e fuso; [CI](https://github.com/ronaldocmc/agente.ia/actions/runs/47368630961). Não demonstra segurança de produção, isolamento adversarial, entrega ou deduplicação semântica.

## Reprodutibilidade
[JSON com proveniência e hashes](RESULTADOS_FECHAMENTO_V1.json) · [CSV](RESULTADOS_FECHAMENTO_V1.csv). O verificador offline `python verificar_fechamento.py /caminho/dos/zips` exige os cinco ZIPs nomeados no JSON, valida hashes internos e recalcula os resultados por execução. Não requer runtime ou rede; não substitui nova execução experimental. Preservar arquivos originais, inclusive rodadas negativas. O snapshot BC08 não é sobrescrito.

## Limites e encerramento
Bancada funcional de desenvolvimento concluída no escopo total/list, autorização e revisão. BC09/E03: rótulos provisórios, dupla anotação e corpus confirmatório não realizados. E06: coleta de esforço humano não realizada. BC10: matriz descritiva, dimensões ausentes; sem pesos/ranking. E07: manuscrito preliminar atualizado, revisão bibliográfica e humana pendentes. Não é release operacional ou artigo pronto para submissão. As branches negativas são registros históricos, não implementações aprovadas. Mar.IA permanece projeto independente.

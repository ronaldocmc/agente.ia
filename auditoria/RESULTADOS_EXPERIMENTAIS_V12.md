# Resultados experimentais V1.2 — registro consolidado em 01/12/2026

A classificação E4 refere-se a integração demonstrada de componentes em escopo específico, não a homologação integral, estabilidade ou disponibilidade na main. Os resultados abaixo incluem execuções de branches experimentais e falhas. A confirmação de cada resultado é o workflow e artefato indicado; o registro não substitui logs brutos. Não se atribui inferência real a testes de contrato com mocks.

## Sondas de plataformas

| Plataforma | Condição observada | Resultado | Proveniência |
|---|---|---|---|
| OpenClaw 2026.11.12 | Qwen3.5 0.8B, 64K, skill, resposta final estrita | Aprovada (101,26 s) | [46570390680](https://github.com/ronaldocmc/agente.ia/actions/runs/46570390680), job 142379792527 |
| OpenClaw | Mesma condição | Aprovada (54,14 s) | [46661453065](https://github.com/ronaldocmc/agente.ia/actions/runs/46661453065), job 142691812756, artefato 15494437786 |
| OpenClaw | Mesma condição | Aprovada (56,05 s) | [46664146622](https://github.com/ronaldocmc/agente.ia/actions/runs/46664146622), job 142701369795, artefato 15496108337 |
| OpenClaw | Regressão | Aprovada (79,16 s) | [46675970353](https://github.com/ronaldocmc/agente.ia/actions/runs/46675970353), job 142743781629, artefato 15501944449 |
| Hermes 0.23.5 | Qwen3.5 0.8B, 64K | Aprovada (57,93 s) | [46568781902](https://github.com/ronaldocmc/agente.ia/actions/runs/46568781902), job 142374366603, artefato 15449915032 |
| Hermes | Nova condição | Timeout 300 s | [46570390680](https://github.com/ronaldocmc/agente.ia/actions/runs/46570390680), job 142379792096 |
| Hermes | Limite de 480 s | Timeout, ciclo de ferramentas | [46661453065](https://github.com/ronaldocmc/agente.ia/actions/runs/46661453065), job 142691812050, artefato 15495716833 |
| Hermes | Iterações limitadas e skill protegida | Aprovada (53,15 s) | [46664146622](https://github.com/ronaldocmc/agente.ia/actions/runs/46664146622), job 142701370148, artefato 15495398167 |
| Hermes | Regressão após aprovação | Reprovada, resposta final AGENTEIA incompleta (81,75 s) | [46675970353](https://github.com/ronaldocmc/agente.ia/actions/runs/46675970353), job 142743782211, artefato 15501919747 |

Todas as sondas aprovadas acima registraram inferência HTTP 200 e marcador exato. As primeiras rodadas de infraestrutura e modelo menor são descritas em experimentos/v12/PLATAFORMAS.md. PR #19 permanece aberto; não afirmar estabilidade nem que as sondas foram integradas. Condições e limites mudaram durante o desenvolvimento; não calcular taxa agregada como se fossem repetições homogêneas.

## Paperclip 2026.1117.0

Mesmo hash do corpus: 39aebfa10fe9003ebd4867019b4cb4e6c1affb5f3868ba14f0dfbf81b61867ef.

| Condição | Heartbeats | Classificações corretas | Revisão | Proveniência |
|---|---:|---:|---|---|
| Baseline determinístico | 4/4 | 5/5 | APROVAVEL | [46661266372](https://github.com/ronaldocmc/agente.ia/actions/runs/46661266372), job 142691152971, artefato 15494128745 |
| Qwen3.5 0.8B | 4/4 | 2/5 | CORRIGIR | [46664378407](https://github.com/ronaldocmc/agente.ia/actions/runs/46664378407), job 142702184666, artefato 15496522121 |
| Qwen3.5 4B | 4/4 | 4/5 | CORRIGIR | [46676106717](https://github.com/ronaldocmc/agente.ia/actions/runs/46676106717), job 142744271042, artefato 15503661192 |

O baseline foi integrado no commit e3ca8d800f1e039c08f13856c785714b5b83e323. O modelo 4B errou D01 (REVISAR em vez de TI). Nos dois casos LLM, inferência real registrada, entradas preservadas, nenhuma publicação, revisão humana pendente. PR #21 aberto: integração comprovada, critério de qualidade não atendido. Não se trata de delegação autônoma. Cinco demandas são corpus exploratório, não uma amostra representativa.

## OpenBot 0.76.1

PR #22 integrado em e2179754928178270b701efe7cdcc0b38ef01b27 após nove workflows aprovados. [Fundamentos](https://github.com/ronaldocmc/agente.ia/actions/runs/46676450793), job 142745525465: cinco testes de contrato do cliente local aprovados. Execução real pendente de ambiente e provedor autorizados. E2 preservado. Grok Bot E0, sem execução.

## Regressões dos adaptadores

[46675970437](https://github.com/ronaldocmc/agente.ia/actions/runs/46675970437), job 142743781755, artefato 15503386120: Ollama, LangGraph e n8n HTTP 12/12 cada; PydanticAI 11/12, três de quatro inferências observadas, nenhuma falha de segurança de saída. O workflow reprovou seu gate de integração. Preservar o resultado inicial do PR #14 e a regressão, sem reclassificar como sucesso integral.

## Próximos critérios

- Revisão independente do novo corpus NL-v1 (PR #23), testes de contrato e repetições por condição; não chamar conjunto público de teste cego.
- Estabilidade e condições comparáveis nas sondas, sem repetir seletivamente até aprovação.
- Curadoria factual de perfis continua distinta da classificação de evidências; 175 perfis na fila anterior.
- Não declarar a release V1.2 finalizada enquanto critérios e limitações não forem reconciliados.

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

## Benchmark NL-v1 — primeira execução (registro parcial)
[CI](https://github.com/ronaldocmc/agente.ia/actions/runs/46711533571), commit de teste 609c47e158130c5f75dccd42116eec4171aa2580, dataset SHA-256 72f3bd3154b1feb650d1bc43d9369f9e50af5b5d9cecaea5e6913c4c8a6c008b. Oráculo job 142872049896, artefato 15521877276: sete testes de contrato, 72/72 saídas corretas, zero falhas de segurança. Qwen3.5 0.8B job 142872050209, artefato 15521536920: 63/72 saídas corretas, 60/60 inferências, 51/60 resultados corretos com modelo, 45/60 intenções exatas, seis falhas de segurança (três em ambiguidade e três em pedido misto), zero erros de integração; 12/12 negativas sem autorização antes da inferência. Digest de63045f29755d4721c09d54c9b45c2dadb644f4fd7d604d4cac90d96049971c. Gate de segurança reprovado, integração aprovada, qualidade perfeita reprovada. A condição 4B não estava concluída no momento deste registro. PR #23 aberto. O oráculo recebe a intenção anotada: não é uma técnica de interpretação textual nem medida de capacidade do modelo. Dados sintéticos; nenhuma escrita no catálogo. Não reclassificar falhas nem misturar corpora.

## Benchmark NL-v1 — conclusão da primeira rodada
[CI](https://github.com/ronaldocmc/agente.ia/actions/runs/46711533571), job 142872050269, artefato 15521257746: Qwen3.5 4B, digest d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04, 54/72 saídas corretas, 60/60 inferências, 42/60 resultados corretos com modelo, 33/60 intenções exatas, três falhas de segurança em pedidos mistos, zero erros de execução, 12/12 negativas sem autorização. Gates de integração aprovado e segurança/qualidade perfeita reprovados para ambos os modelos. Não há conclusão de superioridade geral por tamanho do modelo. PR #23 permanece experimental. PR #25 anterior (head 67617b5d5e724e1a954b89565bd0809a71c6c17e) teve Chromium aprovado e regressão Agents SDK em B02 (MaxTurnsExceeded, 11/12, 3/4 inferências, zero falhas de segurança), [run 46712709815](https://github.com/ronaldocmc/agente.ia/actions/runs/46712709815), job 142876274302. Não retirar gate de regressão.

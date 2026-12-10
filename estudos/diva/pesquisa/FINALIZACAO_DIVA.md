# DIVA — consolidação e gates de finalização
Não substituir evidências negativas por novas tentativas. CI reprovada não autoriza merge da implementação experimental; documentação de resultados negativos pode ser publicada independentemente.

| Etapa | Estado | Evidência / gate |
|---|---|---|
| BC01–03 | integrado | 42/42 baseline |
| BC04 | integrado | 42/42 n8n, 24 chamadas |
| BC05 | R4 integrado | 42/42, 2 envelopes normalizados; PR42 |
| BC06 | R2 integrado | 42/42; PR42 |
| BC07 | R2 integrado | 42/42 por efeito único; 24 replays, 18/42 gate original; PR38 |
| BC08 | integrado | snapshot BC08, PR36 |
| BC09 | corpus dev integrado | CI estrutural, dupla anotação e avaliação real pendentes |
| BC10 | matriz preliminar integrada | métricas incompletas; nenhuma classificação global |

## Intervenções prioritárias
BC05-R1: extrair trace original com toolSummary/terminalReceipt e logs do plugin (evitar expor dados sensíveis); verificar se schema da ferramenta aparece ao modelo, testar consulta única em fixture não vazia com serviço externo, comparar com sonda E02 que funcionou. Instrumentar saída e chamada sem mudar gabarito. Não atribuir a falha ao modelo sem comprovação.
BC06-R1: artefato BC06 registra resposta {"count":0}, pensamento que menciona a chamada mas sessão com 0 tool calls, modelo inferiu HTTP 200. A alteração tool_search off não resolveu. Verificar schema efetivamente oferecido ao modelo e compatibilidade da API de ferramentas; comparar modelo/digest alternativo como variante controlada, não misturar com primeira rodada.
BC07-R1: 16 consultas com dois recibos; 1 consulta com recibo único; uma repetição interrompida por RuntimeError. Investigar eventos de wakeup, identidade de cada run e concorrência no artefato. Guardar recibos brutos de tentativas e chave idempotente por caso; distinguir tentativas duplicadas, efeitos evitados e execuções únicas. Não esconder duplicação por deduplicação da métrica. Homologar com casos de replay antes de repetir corpus.
BC09/E03: revisão independente e corpus confirmatório; executar interpretação e ação como dimensões distintas.
BC10/E06/E07: preencher esforço, persistência, segurança e adequação, análise de sensibilidade, revisão bibliográfica e redação com ameaças à validade. 

## Critério final
Implementações reproduzíveis, resultados positivos e negativos arquivados com versões, corpus e instrumentos; experimentos conclusivos no escopo definido; problemas remanescentes explicitados; publicação da documentação via GitHub Pages e pacote científico. Nenhuma aprovação automática por mera existência de código. Não usar dados reais antes de segurança operacional.

## Fechamento da versão experimental
PR37 integrado e GitHub Pages confirmado. [Manuscrito preliminar](MANUSCRITO_PRELIMINAR.md), [reprodução](REPRODUCAO.md), [experimentos complementares](E04_E05_E06.md). R1 Paperclip reprovada (47323771643); R2 submetida. Diagnóstico BC05/BC06 em CI (47324025131). Não confundir fechamento documental com homologação integral ou conclusão do artigo.

## Fechamento funcional — 10/12/2026
[Resultados finais verificados](FECHAMENTO_BANCADA.md). Cinco condições integradas; E04/E05 9/9 no núcleo local. As intervenções prioritárias acima são histórico da primeira rodada. E03, E06, matriz definitiva e revisão científica permanecem pendentes. Encerramento do incremento de engenharia, não conclusão confirmatória da pesquisa.

## Instrumentação científica pós-fechamento
[Instrumentos de finalização](INSTRUMENTOS_FINALIZACAO.md): matriz BC10 v2 regenerável; E03 fichas sem rótulos provisórios e cálculo de concordância; E06 ficha estruturada de coleta humana e validação. Os instrumentos não contêm coleta independente real. As pendências científicas permanecem explícitas.

## Piloto E03 executable
[Protocolo E03](E03_PILOTO.md): coleta de calibração pública com inferência real prevista no workflow dedicado. A coleta deve ser auditada antes de divulgar números; nenhuma inferência simulada constitui resultado.

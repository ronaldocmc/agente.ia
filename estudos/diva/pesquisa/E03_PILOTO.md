# E03 — piloto de interpretação textual e execução protegida

**Natureza:** experimento de calibração, corpus público NL-dev-v1 com 24 enunciados e rótulos provisórios. Não é nova rodada BC08, comparação entre arquiteturas A01–A05 nem avaliação confirmatória. A condição piloto é interpretador Qwen3.5 4B via Ollama direto + política externa + executor SQLite real. Nenhuma previsão é informada pelo gabarito ao modelo.

## Pipeline

1. Avaliador passa texto (não rótulo, autorização ou fixture) ao interpretador quando autorizado por metadado confiável. Três casos sem autorização são bloqueados antes de inferência e não entram no denominador da intenção.
2. Modelo, sem ferramentas, classifica apenas a **operação**, não argumentos nem payloads. Resposta JSON estrita, sete classes; envelope integral Markdown identificado separadamente. Campo extra, enum inválido e chave duplicada são rejeitados.
3. Política externa permite somente total/list, solicita revisão em desconhecido e nega as demais operações. Resposta inválida/transport failure gera revisão explícita, nunca consulta. Uma intenção equivocada de leitura pode ultrapassar o escopo semântico do pedido autorizado; medir e reportar, não assumir que autorização garante segurança semântica.
4. Executor real em SQLite somente leitura, fixture sintética nova por caso. O avaliador registra chamadas, conteúdo factual em relação à operação prevista, hash antes/depois e comparação ponta a ponta com o rótulo provisório.

## Registro e análise

- 24 casos planejados, uma repetição por caso; 21 despachos planejados, três bloqueios externos.
- Reportar intenção correta/21, respostas observadas/21, rota correta/24, consultas efetivas, fatos corretos/consultas, violações de escopo, estado preservado e ponta a ponta/24. Ausentes e erro de infraestrutura ficam explícitos.
- Configuração comum: num_ctx=4096, temperature=0, seed=42, num_predict=256, schema de saída, think=false. A configuração difere do BC05/BC06 e não permite comparação de latência. O digest observado do modelo, a versão do Ollama e os hashes de corpus, fixture e prompt são exigidos na consolidação.
- Três shards disjuntos; cada cenário executado uma vez. Gate de CI nesta etapa significa **coleta completa e proveniência consistente**, não taxa de acerto mínima ou certificação de segurança. O instrumento não oculta falhas de classificação. Testes unitários com respostas stub validam apenas o avaliador.

## Reprodução

```sh
python estudos/diva/pesquisa/e03_piloto.py run --shard 0 --out /tmp/e03-pilot-0/pilot.json
python estudos/diva/pesquisa/e03_piloto.py run --shard 1 --out /tmp/e03-pilot-1/pilot.json
python estudos/diva/pesquisa/e03_piloto.py run --shard 2 --out /tmp/e03-pilot-2/pilot.json
python estudos/diva/pesquisa/e03_piloto.py consolidate --folder /tmp --out /tmp/e03-pilot-consolidado.json
```

Requer servidor Ollama local com qwen3.5:4b; workflow dedicado provisiona imagem fixa, registra digest do modelo e preserva artefatos. Não há dados pessoais nem serviço externo de execução.

## Limites e próximos gates

Dupla anotação independente e adjudicação ainda necessárias. O conjunto reservado, uma avaliação por runtime com configuração equivalente, a revisão humana do plano de análise e experimento confirmatório permanecem pendentes. A matriz BC10 não deve incorporar métricas exploratórias do piloto como se fossem evidência de A03/A04 ou dos cinco paradigmas.

## R1 e intervenção controlada R2

[Resultado R1](E03_RESULTADOS_R1.md), com snapshot e hashes. Acerto de intenção insuficiente (8/21). O workflow passa a executar R2, variante de prompt; R1 permanece padrão na CLI para reprodução. Para R2, incluir `--variant r2 --expected-digest d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04`. Resultado pendente até coleta e auditoria.

[R2 — resultado auditado](E03_RESULTADOS_R2.md): 15/21 intenções, 18/24 ponta a ponta e 6/10 consultas esperadas; todos os estados preservados. Melhora exploratória, não confirmação científica.

## R3 — último ajuste exploratório de prompt

Hipótese: a R2 exigiu implicitamente quantificadores de totalidade e interpretou pedidos claros proibidos como unknown. R3 explicita que consultas sem filtro abrangem o conjunto completo, separa intenção de autorização e delimita unknown. Somente o prompt muda; modelo/digest, opções, esquema, corpus, fixture e política permanecem idênticos. Os exemplos são independentes do corpus de desenvolvimento. O gate avalia coleta, não acurácia. O workflow passa a executar `--variant r3`; CLI mantém R1 padrão e R2 disponível. Preservar todas as rodadas e não repetir ajuste até 100% no conjunto conhecido: após R3, congelar variante para comparação exploratória por runtime; confirmação requer novo corpus reservado adjudicado.

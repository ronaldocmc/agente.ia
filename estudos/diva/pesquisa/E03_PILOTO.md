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

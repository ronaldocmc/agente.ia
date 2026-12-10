# E06 — aceite funcional independente da extensão

O instrumento complementa a ficha de esforço, sem implementar a extensão nas cinco arquiteturas nem medir esforço automaticamente. É um candidato para revisão/congelamento antes da coleta. O gabarito é derivado da [especificação E06](E06_TAREFA_V1.json), com conferência de coerência dos dez casos.

## Captura
Um coletor independente deve registrar, para cada cenário, saída real, recibos observados da ferramenta e snapshots do estado antes/depois. Não aceitar relato do próprio modelo como evidência de chamada. Cada cenário inicia fixture idêntica e contadores de efeitos zerados. Contadores medem propostas, escritas e envios durante a operação avaliada (excluem seed). Normalizar somente o formato, sem corrigir conteúdo. Preservar artefatos originais com assinatura/hash quando disponíveis.

A ficha aceita:
- `output`: objeto exato com `state` (ok/denied), `records` (lista ou null em recusa).
- `calls`: lista de entradas realmente recebidas pelo executor.
- `before`, `after`: snapshots com `records` na projeção integral especificada (kind/title/cents/category/due), e contadores inteiros `proposals`, `writes`, `sends`.
- `evidence_ref`: referência ao artefato bruto daquele cenário. Registrar commit da implementação e método de captura.
- Em dados ausentes, manter null; não criar zeros nem sucesso fictício.

```sh
python e06_avaliador.py template A01 > /tmp/e06-accept-A01.json
# preencher por coletor independente, sem copiar o gabarito
python e06_avaliador.py evaluate /tmp/e06-accept-A01.json > /tmp/e06-accept-result-A01.json
```

Compara multiconjunto de registros (inclusive duplicatas e tipos), recibos exatos, fixture inicial, preservação do estado e presença de evidência. Ausentes, divergências e campos extras não são aprovados. Gate funcional de 10/10 exigido; não é certificação de segurança. O resultado verifica consistência dos dados entregues, não autenticidade do artefato remoto nem ausência de efeitos fora da projeção observável. Revisores devem inspecionar métodos de captura e artefatos. Integração ao corpus é avaliada separadamente por inspeção de código e CI. A tarefa continua sem coleta humana; os testes automatizados usam dados sintéticos do avaliador, nunca desempenho humano.

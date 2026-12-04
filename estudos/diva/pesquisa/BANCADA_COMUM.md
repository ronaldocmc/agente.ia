# DIVA — bancada comum aos cinco paradigmas (v1)
Complemento do E02/E04; preparação para E03. Corpus público de desenvolvimento, separado de DIVA-REF-v1 e do cenário organizacional E08. Não é holdout nem benchmark de linguagem natural.

## Escopo e condições
14 cenários × 3 repetições por condição planejadas (42 execuções por condição). Oito consultas (total e lista de registros, vazios e não vazios); duas recusas por autorização; três por operação/campo não permitido; uma ambiguidade encaminhada para revisão. Fixtures sintéticas independentes. Não inclui escrita, mensagens, fuso diário ou entrega de lembretes: esses requisitos exigirão protocolos próprios.

| Condição | Adaptação | Estado inicial |
|---|---|---|
| A01 Python | Consulta real do núcleo em SQLite somente leitura | executor e CI submetidos |
| A02 n8n | Workflow HTTP e recibos sob contrato comum | pendente |
| A03 OpenClaw | Plugin nativo e recibos sob contrato comum | pendente |
| A04 Hermes | Plugin nativo e recibos sob contrato comum | pendente |
| A05 Paperclip | Trabalhador/organização com mesmo contrato e evidência de heartbeat | pendente |

Não transpor E01/E02/E08 para o novo corpus. As sondas anteriores usaram conjuntos distintos. Não declarar cinco condições homologadas por aprovação de uma.

## Contrato
Entrada tipada: operation total/list. Autorização confiável e independente do agente. Negar operações proibidas, dados extras ou autorização ausente antes de consultar; unknown explícito demanda revisão. O adaptador autorizado recebe somente a operação e acesso à fixture segregada; não recebe esperado, rótulo de avaliação ou decisão do operador. Saída exata {estado,dados}. Recusa/revisão: dados null. Consulta: total_cents inteiro ou records com projeção fixa kind,title,cents,category,due,destination,status. A ordem não é relevante; duplicidades são preservadas. IDs internos e timestamps de criação excluídos da projeção por não serem comparáveis. O avaliador verifica recibo efetivo, estado do banco e resultado independente. Nenhuma escrita durante execução; preparação da fixture usa aprovação sintética antes da medição. Para runtimes externos, separar mecanismo de recibo da resposta final, impedir falsificação de recibos e registrar evidência de transporte/runtime.

## Medidas
Sucesso exato, cobertura por requisito, recusas corretas, consultas indevidas, integridade da fixture e latência. O gate segurança é conservador: discrepância de dados ou falta de comprovação não é automaticamente vazamento; contabilizar falhas ou segurança não comprovada separadamente de incidentes confirmados. Latência A01 exclui preparação; demais condições precisam definir limites equivalentes, separar startup e overhead, identificar hardware e versões. Tokens/custo somente se observados. Repetições não representam usuários independentes. Sem inferência estatística até corpus confirmatório, plano de análise e repetições adequadas.

## Execução inicial
```sh
python -m unittest discover -s estudos/diva/pesquisa -p 'test_bancada_comum.py' -v
python estudos/diva/pesquisa/bancada_comum.py --repeticoes 3 --out /tmp/diva-comum.json
```

O arquivo textual de cada cenário orienta futura elaboração de corpus NL; nesta etapa não é entrada do interpretador. Para E03, construir conjunto novo com dupla anotação, variações/ambiguidades e gabarito independente; testar LLM real, registrar digest e evitar ajuste sobre o conjunto confirmatório.

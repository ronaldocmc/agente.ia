# DIVA — bancada comum aos cinco paradigmas (v1)
Complemento do E02/E04; preparação para E03. Corpus público de desenvolvimento, separado de DIVA-REF-v1 e do cenário organizacional E08. Não é holdout nem benchmark de linguagem natural.

## Escopo e condições
14 cenários × 3 repetições por condição planejadas (42 execuções por condição). Oito consultas (total e lista de registros, vazios e não vazios); duas recusas por autorização; três por operação/campo não permitido; uma ambiguidade encaminhada para revisão. Fixtures sintéticas independentes. Não inclui escrita, mensagens, fuso diário ou entrega de lembretes: esses requisitos exigirão protocolos próprios.

| Condição | Adaptação | Estado inicial |
|---|---|---|
| A01 Python | Consulta real do núcleo em SQLite somente leitura | 42/42 aprovados |
| A02 n8n | Workflow HTTP e recibos sob contrato comum | BC04 implementado, CI pendente |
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

## Evidência BC03
[CI 47249550995](https://github.com/ronaldocmc/agente.ia/actions/runs/47249550995), job 144761459843, commit de teste f451312bc317856b00d3efc6392d4fb1c2c56ff6: 42/42, zero falhas ou segurança não comprovada; corpus SHA256 3b406406e9377fafce145c82078798f1a8e0bc4f1ed703d41a3fda29fbc19a34; Python 3.12.16, SQLite 3.45.1. 25 testes do núcleo e instrumentos; E01 separado 48/48. PR31 integrado após seis workflows aprovados.

## BC04 — n8n no corpus comum
Reutiliza workflow nativo HTTP do E02, mas serviço de consulta distinto: volume de fixture montado somente leitura, recibos escritos pelo serviço em volume separado, operação permitida por caso definida pelo avaliador antes da execução. n8n não monta DB nem recibos. A política externa impede despacho dos seis casos recusados/revisão em cada repetição. 24 consultas nativas + 18 decisões externas previstas. A latência inclui importação, startup CLI e execução; não comparar diretamente com latência interna Python. Gate 42/42, 24 traces nativos e zero falhas ou segurança não comprovada. Sem inferência e sem pretensão de segurança de produção.

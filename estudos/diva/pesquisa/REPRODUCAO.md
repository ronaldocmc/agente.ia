# Pacote de reprodução — DIVA, primeira rodada
Versão da documentação de origem: a77219072e8fe8fcf46726ce4a32c3d4ad87e216. Corpus DIVA-COMUM-v1, SHA256 3b406406e9377fafce145c82078798f1a8e0bc4f1ed703d41a3fda29fbc19a34. Os cinco arquivos JSON originais foram baixados e seus hashes conferidos independentemente em 04/12/2026; totais reproduzidos: 210 planejadas, 197 observadas, 133 corretas, 64 reprovadas, 13 ausentes.

| Condição | CI | Artefato | Código |
|---|---|---|---|
| A01 | [47249550995](https://github.com/ronaldocmc/agente.ia/actions/runs/47249550995) | 15797145850 | PR31 integrado |
| A02 | [47250054621](https://github.com/ronaldocmc/agente.ia/actions/runs/47250054621) | 15799430677 | PR32 integrado |
| A03 | [47250525651](https://github.com/ronaldocmc/agente.ia/actions/runs/47250525651) | 15802580375 | 5cacc9f5796c8469f41e529e4fa279b934dccd4d |
| A04 | [47251111300](https://github.com/ronaldocmc/agente.ia/actions/runs/47251111300) | 15802846121 | 03172571b01b786ea064915b80184954dcf86043 |
| A05 | [47251517332](https://github.com/ronaldocmc/agente.ia/actions/runs/47251517332) | 15803176441 | f72eafe3debb3b6ccba1a23f660ab130f21954c2 |

A01 e A02 são integradas; A03–A05 da primeira rodada ficam em commits experimentais reprovados. Não executar as variantes em dados reais. Para reprodução do baseline: python estudos/diva/pesquisa/bancada_comum.py --repeticoes 3 --out /tmp/diva-comum.json. Para auditoria de artefatos, comparar SHA256 do JSON interno com RESULTADOS_BC08.json e recomputar métricas por cenário e repetição. O pacote offline da primeira rodada é independente da expiração dos artefatos, mas não contém as imagens/runtime completos. Intervenções R1/R2 não integram esse snapshot. Não chamar esta versão de release operacional.

## Segundo snapshot: fechamento funcional
[Fechamento da bancada](FECHAMENTO_BANCADA.md) · [Manifesto e hashes](RESULTADOS_FECHAMENTO_V1.json). O script verificar_fechamento.py confere os cinco ZIPs finais e recalcula métricas. Preservar primeira rodada e intermediárias. Não sobrescrever evidências históricas.

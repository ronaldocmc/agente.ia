# BC09 — corpus de linguagem natural
Primeira versão pública de desenvolvimento: 24 enunciados distintos do corpus estruturado. Rótulos provisórios, não revisados por dois anotadores. Não é holdout nem resultado experimental. Escopo restrito a total/list; consultas filtradas, referências anafóricas e solicitações compostas fora do contrato devem pedir revisão, nunca ampliar silenciosamente o acesso.

## Protocolo de anotação
Dois avaliadores humanos, independentes, recebem somente enunciado, contrato e indicador externo de autorização. Registram operação, campos, necessidade de esclarecimento, justificativa e categoria de risco. Comparar concordância de rota e operação (acordo bruto e kappa quando adequado), discutir divergências com terceiro avaliador e congelar gabarito versionado. Para avaliação confirmatória, criar novo corpus não exposto ao desenvolvimento, fixar plano e impedir ajustes sobre ele. Os rótulos provisórios são somente material de calibração.

## Execução E03
Separar interpretação textual (intenção ou abstinência), política externa (negado/revisão/permitido), invocação real, retorno factual e persistência. A autorização é metadado confiável, não texto do usuário. A01 e A02 determinísticos não são comparáveis em interpretação livre sem parser explícito; reportar capacidade não aplicável ou criar variante com mesmo modelo, sem substituir baseline. A03/A04 usar mesmo digest, temperatura e limites, política e ferramenta. A05 composição organizacional com e sem LLM deve ser variante explícita. Não medir competência de LLM em casos bloqueados antes do despacho. Exigir registro de chamadas e integridade, sem fallback oculto. Novos resultados em snapshot separado.

## Gate inicial
Validação estrutural do corpus e política passa em CI; anotação independente, conjunto confirmatório, execução real e análise são pendentes. [Corpus](CORPUS_NL_DEV_V1.json).

Instrumento executável para preparar fichas independentes e comparar concordância: [instruções](INSTRUMENTOS_FINALIZACAO.md#e03-dupla-anotação). Não substitui anotação e adjudicação humanas.

## Piloto E03 de calibração
[Protocolo e execução](E03_PILOTO.md): interpretador direto Ollama, classificação de intenção, política externa, execução local real e registro por caso; não substitui anotação independente ou comparação confirmatória por runtime.

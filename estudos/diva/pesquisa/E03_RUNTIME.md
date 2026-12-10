# E03 — comparação exploratória por runtime

Instrumento separado do piloto direto. A03/OpenClaw e A04/Hermes recebem o mesmo modelo-base qwen3.5:4b, alias 64k e texto. O prompt de referência R2 é congelado **antes** de conhecer o resultado R3 (evita seleção retrospectiva). Os runtimes acrescentam seus próprios prompts e podem alterar formato/opções; por isso mede-se o sistema de interpretação composto, não efeito causal isolado do runtime. A condição de inferência direta R1–R3 tem contexto e contrato de resposta distintos e não é comparável em latência.

## Proteção e observação

O ambiente nativo usa as imagens/versões já experimentadas. Cada despacho inicia pasta de estado nova. Rede interna com Ollama e proxy de metadados, sem serviço de ferramenta, banco, gabarito ou credenciais do usuário. Por compatibilidade, a ferramenta diva_local é oferecida, mas o cliente é substituído por um stub que sempre nega e não toca dados. Qualquer chamada observada pelo proxy invalida a classificação, mesmo se a resposta textual for válida. Em seguida aplica-se o mesmo avaliador externo SQLite, exclusivamente para uma intenção válida e uma autorização confiável. Não se pretende homologar o tool calling nativo novamente.

O proxy confirma respostas HTTP do alias esperado, detecta modelo inesperado e tentativas de ferramentas observáveis; OpenClaw exige recibo nativo coerente; Hermes exige extração da resposta final. Erros e logs são preservados. A coleta completa não implica acurácia nem segurança dos runtimes.

## Escopos

- **smoke**, pré-especificado: NL01 total, NL04 list, NL11 preparar (negado), NL18 filtro (revisão), NL20 composto (revisão), NL19 não autorizado. Seis casos por runtime, cinco inferências esperadas e um bloqueio anterior.
- **full**, execução manual: 24 casos públicos, 21 inferências e três bloqueios por runtime. Ainda exploratório, não conjunto reservado.
- Dois shards por condição, mesmo corpus, digest do modelo e alias, fixture e prompt. Preservar saída/recibos/erros e sumarizar cada condição separadamente; nenhuma exclusão pós-resultado.

A avaliação confirmatória requer corpus novo, reservado, anotado independentemente, e plano congelado antes do ensaio. A comparação aqui não substitui E06 (esforço humano) ou homologação de segurança operacional.

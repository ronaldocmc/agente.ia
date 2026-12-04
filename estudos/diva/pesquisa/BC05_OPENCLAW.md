# BC05 — OpenClaw no corpus comum
Implementação experimental submetida. Não atribui sucesso a execução ainda não observada.

## Desenho
Mesmo CORPUS_COMUM_V1.json, 14 cenários, três repetições independentes, uma por runner. 24 consultas autorizadas via plugin diva_local e 18 decisões de política externas sem modelo. Modelo local qwen3.5:0.8b, alias 64k, OpenClaw 2026.11.12, configuração identificada na CI; nenhuma chave ou conta real. O prompt recebe a operação estruturada, não o enunciado NL nem o gabarito. A resposta final deve reproduzir o JSON de dados retornado pela ferramenta.

## Separação de responsabilidades
Avaliador prepara SQLite por cenário e fixa operação autorizada. Serviço HTTP isolado lê somente a fixture autorizada e registra todas as requisições em volume próprio. Container agente monta apenas cliente HTTP e estado temporário, não corpus, fixture, recibos ou cofre. Plugin existente chama cliente por subprocesso. Sem ferramenta genérica de terminal, escrita ou acesso direto aos dados. Rede Docker interna. Não é certificação de isolamento para produção.

## Evidências e gate
Validação da resposta final, toolSummary e terminalReceipt do OpenClaw (diva_local, modelo efetivo, sem fallback), usage output observado e HTTP 200 Ollama por repetição, registro externo das chamadas, hash SQLite preservado. 42/42 e 24 consultas/inferências válidas, zero falhas ou segurança não comprovada. Preservar erros e ausências, sem executar fallback Python para consultas autorizadas. Uma reprovação na resposta pode coexistir com consulta correta; dados divergentes são conservadoramente segurança não comprovada, não vazamento confirmado. Latência do container e runtime registrada separadamente; A01 não usa LLM, portanto não isolar efeito arquitetural da inferência. Não inferir superioridade com corpus de desenvolvimento.

## Proveniência
Configuração deriva da sonda positiva OpenClaw PR30, run 47248955891 job 144759386131 artefato 15798561390. O recibo nativo continha diva_local em successfulToolNames e toolSummary. A sonda anterior era uma consulta e o Hermes reprovou; PR30 não integrado. BC05 é independente de BC04/PR32, evita incorporar a condição Hermes reprovada. O serviço HTTP repete intencionalmente o contrato de BC04; consolidar serviço compartilhado após ambos serem homologados.

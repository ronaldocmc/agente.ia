# INC06–09 — Plataformas
OpenClaw e Hermes: sonda automatizada de agente com skill contendo marcador aleatório não incluído na pergunta, usando Ollama em rede Docker interna. Registra versão, imagem, modelo, stdout/stderr e log do Ollama. Resultado positivo sugere acesso ao conteúdo da skill; não prova ferramenta específica, memória persistente, segurança ou benchmark integral. Hermes usa imagem latest com digest registrado (não lockfile). As sondas ainda não foram executadas neste incremento; falha pode ser infraestrutura, configuração ou modelo. Não publicar dados reais, credenciais ou mounts de host.
 
Referências de configuração: https://docs.openclaw.ai/cli/agent ; https://docs.openclaw.ai/providers/ollama/configuration ; https://docs.openclaw.ai/tools/skills ; https://hermes-agent.nousresearch.com/docs/user-guide/docker ; https://hermes-agent.nousresearch.com/docs/guides/local-ollama-setup .
 
## Paperclip, OpenBot e Grok Bot
Aplicar os laboratórios existentes em instância isolada, não na organização institucional. Paperclip: quatro agentes, adaptador real, issue sintética, delegação, revisão, decisão humana e ausência de aprovação automática. Registrar IDs das issues/runs, estado anterior/posterior, logs e custos quando disponíveis. Referência da API: https://docs.paperclip.ing/reference/api/overview/ . OpenBot: duas funções separadas, catálogo sintético, relatório e revisão; requer provedor e conta autorizados conforme configuração. Grok Bot: conta autorizada, mesma tarefa e evidência de revisão; se indisponível, marcar não executado. Não automatizar criação de contas, login, aceite de termos ou credenciais. Usar o formulário JSON de evidência e o validador; validação estrutural não certifica veracidade. Não atribuir E4 sem inspeção do log real.
 
- Paperclip: ../../laboratorios/paperclip-13/README.md
- OpenBot: ../../laboratorios/openbot-251/README.md
- Protocolo anterior: ../../laboratorios/tutoriais-tecnologia/PLATAFORMAS_V11.md

## Diagnóstico da primeira execução PR #17
[CI](https://github.com/ronaldocmc/agente.ia/actions/runs/46566727360). OpenClaw 2026.11.12: agente iniciou, POST /api/chat retornou 400 por prompt superior ao contexto efetivo de 4096 tokens (artefato 15448317115). Hermes 0.23.5: s6 iniciou como root, falhou ao ajustar ownership/grupos e saiu 111; nenhum POST de inferência (artefato 15449260525). Não registrar E3 para nenhuma sonda.

Correção: contexto efetivo Ollama 32768, num_ctx explícito e skill no workspace OpenClaw, ferramenta limitada à leitura. Hermes: imagem fixada pelo digest observado, execução direta do binário como UID/GID 10000, docker-init para reaper, HERMES_HOME descartável, skill pré-carregada e toolset skills. Não ampliar capabilities do contêiner nem executar serviços supervisionados como root para esta sonda de CLI. Não montar dados reais. Referências: https://docs.openclaw.ai/providers/ollama/recipes e https://hermes-agent.nousresearch.com/docs/user-guide/docker ; https://hermes-agent.nousresearch.com/docs/reference/cli-commands . As mudanças são hipóteses de correção fundamentadas nos logs; nova CI necessária.

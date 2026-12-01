# INC06–09 — Plataformas
OpenClaw e Hermes: sonda automatizada de agente com skill contendo marcador aleatório não incluído na pergunta, usando Ollama em rede Docker interna. Registra versão, imagem, modelo, stdout/stderr e log do Ollama. Resultado positivo sugere acesso ao conteúdo da skill; não prova ferramenta específica, memória persistente, segurança ou benchmark integral. Hermes usa imagem latest com digest registrado (não lockfile). As sondas ainda não foram executadas neste incremento; falha pode ser infraestrutura, configuração ou modelo. Não publicar dados reais, credenciais ou mounts de host.
 
Referências de configuração: https://docs.openclaw.ai/cli/agent ; https://docs.openclaw.ai/providers/ollama/configuration ; https://docs.openclaw.ai/tools/skills ; https://hermes-agent.nousresearch.com/docs/user-guide/docker ; https://hermes-agent.nousresearch.com/docs/guides/local-ollama-setup .
 
## Paperclip, OpenBot e Grok Bot
Aplicar os laboratórios existentes em instância isolada, não na organização institucional. Paperclip: quatro agentes, adaptador real, issue sintética, delegação, revisão, decisão humana e ausência de aprovação automática. Registrar IDs das issues/runs, estado anterior/posterior, logs e custos quando disponíveis. Referência da API: https://docs.paperclip.ing/reference/api/overview/ . OpenBot: duas funções separadas, catálogo sintético, relatório e revisão; requer provedor e conta autorizados conforme configuração. Grok Bot: conta autorizada, mesma tarefa e evidência de revisão; se indisponível, marcar não executado. Não automatizar criação de contas, login, aceite de termos ou credenciais. Usar o formulário JSON de evidência e o validador; validação estrutural não certifica veracidade. Não atribuir E4 sem inspeção do log real.
 
- Paperclip: ../../laboratorios/paperclip-13/README.md
- OpenBot: ../../laboratorios/openbot-251/README.md
- Protocolo anterior: ../../laboratorios/tutoriais-tecnologia/PLATAFORMAS_V11.md

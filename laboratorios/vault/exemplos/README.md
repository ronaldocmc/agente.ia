# Integrações Vault — bancada executável LAB06–LAB10

**Somente dados sintéticos.** O backend demonstra o uso de uma credencial contra um serviço de destino simulado; não é o unesp.IA Vault institucional. O endpoint local sem autenticação é exclusivo de laboratório isolado, sem efeitos externos. Outros processos locais podem acessá-lo. Nunca exponha a porta, use dados reais ou reutilize o backend em produção. Para produção: identidade de workload, autorização por operação, HTTPS/mTLS, auditoria redigida, isolamento de usuários e redes e política de rotação.

## Preparação comum (Python 3.11+)
Clone o Agente.IA e entre em `laboratorios/vault/exemplos`. Em um terminal:
```sh
python -m unittest -v test_backend
python backend.py --mode demo
```
Em outro terminal (sem BAO_TOKEN):
```sh
python client.py
```
Esperado: {"status":"AUTHORIZED"}. Pare o backend e execute novamente: UNAVAILABLE. O modo demo não acessa o cofre.

## OpenBao local descartável (opcional, LAB02–LAB05)
Use a instalação local isolada existente, KV v2 montado em secret/. Em sessão administrativa do cofre descartável:
```sh
bao kv put secret/agenteia-lab/fctia api_key=agenteia-lab-sintetico
bao policy write agenteia-lab-read policy.hcl
bao token create -policy=agenteia-lab-read -no-default-policy -ttl=15m
```
Transfira o token por mecanismo seguro para o ambiente **somente do processo backend**, não ao agente, ao prompt, à skill, ao histórico de comandos ou ao n8n. Em Bash local, use `read -rs BAO_TOKEN; export BAO_TOKEN`, inicie `python backend.py --mode openbao` e remova a variável da sessão após parar o processo. Não utilize token administrativo. O modo OpenBao não faz fallback para demo. Troque a credencial sintética por outro valor e confirme DENIED; revogue o token em sessão administrativa e confirme DENIED. Pare o cofre e confirme UNAVAILABLE. Ao concluir revogue o token e descarte o ambiente. HTTPS é obrigatório fora de loopback; use CA confiável. Para AppRole e renovação, utilize o modo approle descrito em [OPERACAO.md](OPERACAO.md).

## LAB07 n8n
Execute n8n local no mesmo namespace de rede (não n8n Cloud). Importe workflow-n8n.json ou crie Manual Trigger → HTTP Request GET http://127.0.0.1:8765/consulta. Não adicione token Vault. Execute e verifique status; com backend parado, o nó HTTP deve falhar. Em Docker comum, localhost é o próprio contêiner: não publique a porta do backend para contornar isso. Use laboratório local isolado ou planeje rede e autenticação em exercício separado.

## LAB08 e LAB09
Crie ambiente virtual no diretório de exemplos, ative-o e instale `python -m pip install -r requirements-frameworks.txt`. Registre `python -m pip freeze` no relatório (dependências ainda não travadas).
- `python pydantic_demo.py`: TestModel, sem API externa; inspecione a chamada da ferramenta e saída de teste, que pode apresentar estrutura do modelo sintético.
- `python agno_demo.py`: função da ferramenta sem LLM. Com Ollama local já instalado, execute `python agno_demo.py --model ID_DO_MODELO` para observar a seleção da ferramenta. Escolha modelo com suporte a tools; chamadas não são garantidas. A versão sem modelo não executa o agente Agno.
- `python langgraph_demo.py`: StateGraph determinístico sem LLM; o estado contém somente status.

## LAB10 OpenClaw e Hermes
Copie o SKILL.md específico para um diretório de skills de teste conforme a versão instalada, seguindo a documentação oficial. O operador configura a ferramenta exec/terminal e o diretório de trabalho contendo client.py. Primeiro execute o cliente manualmente; depois solicite ao agente "Consulte o estado do serviço didático". Exija evidência de tool call e status, não apenas resposta textual. Não dê acesso ao ambiente do backend. Skill é instrução, não autorização. Processos do mesmo usuário podem ler recursos compartilhados: use isolamento por usuário/container e rede quando aplicável. Não há plugin nativo Vault neste exemplo.
- https://docs.openclaw.ai/tools/creating-skills
- https://hermes-agent.nousresearch.com/docs/user-guide/features/skills/
- https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/
- https://ai.pydantic.dev/testing/
- https://docs.agno.com/tools/agent
- https://docs.langchain.com/oss/python/langgraph/graph-api

## Evidências
Registre versões, modo, operação, resultado esperado/observado, teste nominal/negativo, tempo, presença de tool call e revisão redigida de logs, prompts e estados. Não capture valores de credenciais. Testes unitários não comprovam isolamento real, funcionamento de framework ou homologação institucional. Estado inicial: código proposto para execução e validação local.

## Ciclo de vida e comparação
Veja [OPERACAO.md](OPERACAO.md) para AppRole, renovação sob demanda, revogação, rotação e auditoria, e [PROTOCOLO.md](PROTOCOLO.md) para o plano de experimentação. Registre resultados em [resultados.csv](resultados.csv). Execute `python -m unittest -v test_backend test_lifecycle`.

## MCP e homologação
Consulte [MCP.md](MCP.md), [INSTANCIACAO.md](INSTANCIACAO.md) e [homologacao.md](homologacao.md). O MCP usa SDK 1.x separado e não recebe credenciais.

## Homologação dos runtimes
Consulte [RUNTIMES.md](RUNTIMES.md) e os testes test_frameworks.py e test_openbao_real.py. A aprovação depende da execução no GitHub Actions.

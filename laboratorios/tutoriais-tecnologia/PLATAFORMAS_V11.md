# Protocolo complementar — plataformas de agentes V1.1

## Smoke tests automatizados (sem conta)
OpenClaw e Paperclip: instalar o pacote publicado em contêiner Node dedicado, registrar versão e saída de ajuda, sem onboarding nem gateway. Hermes: imagem oficial, comando de versão. OpenBot: imagem oficial, comando de versão, sem login, sem porta publicada. A inicialização dos comandos ocorre sem rede, sem segredos, sem montagem do repositório ou socket Docker. Downloads usam rede apenas na preparação. A execução do smoke test não prova funcionamento da organização ou agente.

Referências consultadas: https://docs.openclaw.ai/install ; https://docs.paperclip.ing/reference/cli/installation/ ; https://hermes-agent.nousresearch.com/docs/user-guide/docker ; https://github.com/nightly-labs/openbot/blob/main/docs/docker.md . A documentação do OpenBot informa que o servidor remoto depende de login e conexão de provedor para uso completo. Não automatizar cadastro de conta, login, aceite de termos ou uso de credenciais reais.

## Homologação supervisionada
| Plataforma | Cenário obrigatório | Evidência mínima |
|---|---|---|
| OpenClaw | Workspace isolado, skill de consulta, ferramenta autorizada, tentativa de escrita negada | Versão, sessão, chamada e retorno, decisão |
| Hermes | Skill de consulta e recuperação, sessão separada, tentativa não autorizada | Versão, configuração redigida e resultado |
| Paperclip | Escritório Virtual Alfa, quatro papéis, issue, delegação, revisão e aprovação humana | Versão, adaptador, IDs de issues/runs, resultado e custo |
| OpenBot | Dois agentes, triagem de solicitações e revisão humana | Versão, licença confirmada, workspace, transferência e artefatos |
| Grok Bot | Conta autorizada, papéis e tarefa fictícia com revisão | Disponibilidade, versão/edição quando informada, modo de transferência e resultado |

Usar apenas catálogo e demandas sintéticos, VM descartável, credenciais de teste fornecidas pelo operador, privilégios mínimos, limites de custo. Nenhuma operação externa sem autorização. Se a ferramenta não está disponível, marcar não executado; não substituir por simulação apresentada como execução real. As cinco plataformas permanecem pendentes de homologação funcional até registro dessas evidências.

O baseline Paperclip verifica as cinco demandas e a duplicidade sem executar o Paperclip. Grok Bot não dispõe de teste de conta automatizado neste repositório.

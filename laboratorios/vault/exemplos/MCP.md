# LAB10 — extensão MCP: operação protegida sem expor o segredo

## Arquitetura
Host/agente → cliente MCP → servidor MCP (stdio) → endpoint fixo local → backend → Secret Provider → OpenBao. O backend usa a credencial no destino sintético. Não existe ferramenta de leitura arbitrária de segredos. O contrato MCP expõe exclusivamente consultar_servico(), sem argumentos, e devolve status. MCP é protocolo de ferramentas, não substitui autenticação ou autorização do backend.

## Executar
Use Python 3.11+ e ambiente virtual descartável no diretório laboratorios/vault/exemplos.
```sh
python -m pip install -r requirements-mcp.txt
python backend.py --mode demo
```
Em outro terminal com ambiente virtual e sem BAO_TOKEN, BAO_ROLE_ID ou BAO_SECRET_ID:
```sh
python mcp_client.py
```
Esperado: {"status":"AUTHORIZED"}. Pare o backend e repita: UNAVAILABLE. Para usar cofre descartável, substitua o modo demo por openbao ou approle conforme OPERACAO.md. Não execute o servidor MCP dentro do processo que possui o token. O cliente de referência não necessita de LLM.

## Configuração de um host MCP
Em um host que aceite servidores stdio, cadastre o executável Python do ambiente virtual e o caminho absoluto de mcp_server.py como único argumento. Não adicione tokens ou segredos à configuração. Consulte a documentação específica do host. Autorize somente consultar_servico e confira o tool call, não apenas a resposta em linguagem natural. Não presuma compatibilidade com todos os hosts. Nenhum plugin nativo de OpenClaw/Hermes é instalado por este exemplo.

## Testes
Com o backend manual desligado e porta 8765 livre:
```sh
python -m unittest -v test_backend test_lifecycle test_mcp
```
Os testes MCP iniciam servidor stdio real via SDK e um backend HTTP sintético. Não usam OpenBao real ou LLM; a execução deve ser verificada. A família 1.x do SDK foi escolhida para preservar as APIs FastMCP e ClientSession; a linha 2.x exige migração. Registre pip freeze para reprodução.

## Limites
Somente laboratório local, sem dados reais. O HTTP de loopback não autentica chamadores: isolamento por usuário/container, controle de ferramentas, identidade de workload e autorização por operação são requisitos de implantação, não resultados demonstrados. Stdio não oferece segurança contra um host malicioso. Em servidores distintos, use transporte autenticado, TLS e políticas de rede; não exponha a porta 8765. Não disponibilize funções que retornem segredos ou aceitem caminhos arbitrários. Não instale em produção.

Referência: https://github.com/modelcontextprotocol/python-sdk/tree/v1.x e https://py.sdk.modelcontextprotocol.io/migration/

## Homologação dedicada
O workflow `Vault - testes didaticos` possui o job independente `mcp-integracao`. Ele instala o SDK MCP 1.x, registra versões e executa quatro testes usando o servidor FastMCP real por stdio: autorizado, negado, falha do provedor e backend desligado. O cliente também verifica que a única ferramenta anunciada não exige nem anuncia parâmetros. Consulte o artefato `resultado-integracao-mcp` e o SHA associado. A aprovação é condicionada ao resultado efetivo; não implica validação de OpenBao real ou segurança de produção.

## Resultado confirmado
PR #2, SHA 7cd7a3c: SDK mcp==1.30.0; 4 testes aprovados em 2.891 s. [Log do job](https://github.com/ronaldocmc/agente.ia/actions/runs/46330434602/job/141558757543). Merge ba328742 confirmado. Resultado restrito ao MCP stdio e backend sintético, sem OpenBao real.

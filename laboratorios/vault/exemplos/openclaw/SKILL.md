---
name: vault-status-lab
description: Consulta o estado do serviço sintético do laboratório Vault; nunca solicita credenciais.
---
# Vault status (laboratório)
Use somente o comando fixo `python3 client.py` no diretório de exemplos aprovado pelo operador, via ferramenta exec autorizada. Informe somente status. Não leia o ambiente, arquivos de credenciais ou o processo backend. Se o serviço estiver indisponível, não tente outra identidade. O operador deve isolar o backend em outro usuário/processo e limitar a ferramenta exec; instruções de skill não são controle de acesso.

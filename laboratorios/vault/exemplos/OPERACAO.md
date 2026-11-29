# LAB04, LAB11–LAB13 — Ciclo de vida de credenciais

Somente OpenBao descartável e dados sintéticos. Não conecte a produção. Execute a partir de laboratorios/vault/exemplos. Separe a sessão administrativa da sessão do backend e do agente.

## 1. AppRole e privilégio mínimo (LAB04)
Com KV v2 e AppRole habilitados no cofre local descartável (execute a habilitação apenas se ainda não existir):
```sh
bao auth enable approle
bao kv put secret/agenteia-lab/fctia api_key=agenteia-lab-sintetico
bao policy write agenteia-lab-approle approle-policy.hcl
bao write auth/approle/role/agenteia-lab token_policies=agenteia-lab-approle token_no_default_policy=true token_type=service token_ttl=60s token_max_ttl=5m secret_id_ttl=10m secret_id_num_uses=1
bao read -field=role_id auth/approle/role/agenteia-lab/role-id
bao write -f auth/approle/role/agenteia-lab/secret-id
```
O último comando exibe o SecretID e seu accessor; mantenha a sessão restrita, sem gravação, e não copie esses valores para relatórios. Em outro terminal Bash dedicado ao backend, leia os valores interativamente, sem histórico:
```sh
read -r BAO_ROLE_ID
read -rs BAO_SECRET_ID; echo
export BAO_ROLE_ID BAO_SECRET_ID
python backend.py --mode approle
```
Em terminal independente, sem essas variáveis, execute python client.py. O primeiro acesso realiza login; a credencial de bootstrap é descartada da sessão lógica e o token permanece no processo. Remova as variáveis da shell após encerrar o backend. Em produção, utilize entrega segura de SecretID (por exemplo response wrapping) ou identidade de workload; ambiente de processo não é cofre.

## 2. Renovação sob demanda e revogação (LAB11)
Faça consultas durante o TTL; após 60% da duração retornada pelo servidor, a próxima consulta tenta renovar o token. Não há thread de renovação em background. Se ficar ocioso até expirar, falha fechada. Limite máximo continua imposto pelo OpenBao. Qualquer erro invalida a sessão didática, sem fallback e sem novo login silencioso. Após falha, operador deve investigar e provisionar novo SecretID de uso único antes de reiniciar. Para revogar o token em laboratório, o administrador pode usar o accessor do token (não confundir com accessor do SecretID) identificado de modo seguro pelo operador; nunca publique accessors. Verifique também expiração natural. A política só permite ler o caminho fixo e renew-self, não criar tokens ou escrever segredos.

## 3. Rotação (LAB12)
O destino simulado aceita exatamente a versão configurada em arquivo controlado pelo operador; a versão não vem do agente. Inicie com:
```sh
printf '1\n' > target-version.txt
python backend.py --mode openbao --target-version-file target-version.txt
```
Use BAO_TOKEN restrito conforme README. Em sessão administrativa, obtenha a versão atual via bao kv metadata get secret/agenteia-lab/fctia; substitua N pela versão observada:
```sh
bao kv put -cas=N secret/agenteia-lab/fctia api_key=agenteia-lab-sintetico-v2
```
Antes de alterar o destino, consulte o cliente: DENIED (desalinhamento intencional). Depois altere o destino com troca atômica no mesmo diretório:
```sh
printf '2\n' > target-version.tmp
mv target-version.tmp target-version.txt
```
Agora o cliente deve retornar AUTHORIZED. O teste unitário confirma que o destino versão 2 recusa o valor antigo. KV v2 mantém versões antigas segundo retenção: não confunda escrever uma versão com invalidar credenciais no serviço real. Este procedimento gera uma janela de indisponibilidade intencional; não é algoritmo de rotação sem downtime. Em produção, orquestre emissão no serviço de destino, validação, transição, revogação e rollback autorizado; o cofre não garante isso sozinho.

## 4. Auditoria (LAB13)
Execute com --audit para emitir JSON em stderr do backend: event_id, timestamp UTC, operation, result e duration_ms. Nenhum payload, token, identificador de bootstrap, segredo ou exceção é registrado. O evento descreve a operação do laboratório, não autentica a identidade do agente nem substitui a auditoria nativa OpenBao. Em ambiente controlado, encaminhe os eventos a coletor protegido e examine os logs de auditoria nativos do cofre sem desabilitar HMAC. Não habilite opções inseguras para criação remota de dispositivos de auditoria; siga a configuração da versão instalada. O log de aplicação é demonstrativo, não imutável.

## 5. Testes
```sh
python -m unittest -v test_backend test_lifecycle
```
Os testes usam mocks e loopback; não comprovam execução do OpenBao ou frameworks reais. Registre evidências sem valores sensíveis. Descarte o cofre e remova os arquivos locais ao terminar.

Referências oficiais:
- https://openbao.org/docs/auth/approle/
- https://openbao.org/docs/concepts/tokens/
- https://openbao.org/docs/secrets/kv/kv-v2/
- https://openbao.org/docs/audit/

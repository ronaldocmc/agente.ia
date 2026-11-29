# Somente leitura da credencial didática e renovação do próprio token.
path "secret/data/agenteia-lab/fctia" {
  capabilities = ["read"]
}
path "auth/token/renew-self" {
  capabilities = ["update"]
}

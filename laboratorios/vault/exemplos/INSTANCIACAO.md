# LAB16 — instanciação institucional de referência (não implantada)

Preservar a independência do Agente.IA, do unesp.IA Vault e dos sistemas consumidores. O Agente.IA é material didático, não serviço de produção. Cada aplicação mantém sua própria configuração, processo e identidade; nenhum segredo fica no repositório.

| Aplicação | Identidade sugerida | Escopo proposto |
|---|---|---|
| FCT.IA | workload-fctia | credenciais próprias, Google Workspace e modelos quando autorizados |
| PTEUC.IA | workload-pteucia | credenciais próprias e integrações PROEC |
| Observar.IA | workload-observaria | credenciais próprias e fontes autorizadas |

As identidades e os escopos acima são propostas, não inventário verificado. Não presumir acesso compartilhado ao Google Workspace ou a modelos. Segredos compartilhados exigem autorização explícita e avaliação de impacto.

## Servidores independentes
Cada aplicação consulta um endpoint DNS HTTPS configurável por implantação e possui identidade restrita. O Vault pode residir em servidor independente. O servidor MCP não é obrigatório para acesso ao Vault: a aplicação pode chamar seu Secret Provider diretamente. Não compartilhar tokens ou banco de credenciais entre projetos. O tráfego para serviços de destino sai da aplicação autorizada. Definir CA confiável, regras de rede, timeout, política de renovação, disponibilidade e auditoria central protegida. Não usar fallback privilegiado. Documentar proprietário, recuperação, rotação e revogação.

## Portões de homologação
1. Identificar repositório institucional, versão e responsáveis; revisar contratos reais.
2. Validar laboratório isolado com OpenBao real: autenticação, políticas cruzadas, TTL, revogação, rotação, recuperação e auditoria.
3. Validar integrações reais com os runtimes selecionados; registrar evidências sem segredos.
4. Validar ambiente de homologação institucional separado, TLS e autorização por workload.
5. Aprovação de responsáveis, plano de rollback, operação e incidentes.

Nenhuma credencial, servidor ou aplicação institucional foi acessado por este roteiro. Não confundir código didático ou CI sintética com aprovação de produção.

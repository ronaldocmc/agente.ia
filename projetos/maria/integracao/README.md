# Mar.IA — Paperclip + Hermes

Primeiro incremento de integração, em ambiente sintético. Não é implantação nem homologação dos runtimes reais.

- organization.json: organização desejada com coordenadora e nove especialistas. Formato interno Mar.IA; ainda requer provisionador/importador compatível com versão do Paperclip.
- plugin-maria: contrato nativo Hermes (args dict, retorno JSON string). Exposição restrita a consultas. Instalação no runtime real pendente.
- bridge.py: acesso SQLite somente leitura, operações day e memory, sem aprovação e sem credenciais externas.
- worker.py: contrato local de tarefa para futuro adaptador Paperclip; autorização por função e recibo idempotente separado. Não confia em identidade fornecida pelo LLM; o futuro adaptador autenticado deve vincular a identidade à tarefa. Atualmente chamado somente por operador/testes confiáveis.
- test_integration.py: testes locais do contrato, subprocesso real da ponte, preservação do banco, recusa e replay.

Executar:
```sh
python -m unittest discover -s projetos/maria/integracao -p 'test_*.py' -v
```

Próximas etapas: fixar versão e provisionar instâncias isoladas do Paperclip e Hermes; cadastrar organização e agentes por API oficial; vincular identidade e permissões ao heartbeat; instalar plugin e testar inferência com LLM real; validar delegação e recibos; adicionar supervisão humana, Vault e isolamento por usuário antes de conectar dados reais. PydanticAI será usado para agentes especializados mediante homologação separada. OpenClaw permanece alternativa. Não compartilhar banco, credenciais ou sessões com DIVA.

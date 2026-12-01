# Matriz de evidências V1.2
E0 inventariado (inclui evidência ainda não classificada); E1 documentação oficial revisada com data; E2 instalação; E3 execução funcional de mecanismo específico; E4 integração demonstrada de componentes; E5 experimento reproduzível com protocolo e resultados. Níveis não certificam a plataforma inteira nem constituem uma escala cumulativa de segurança.
 
O registro inicial classifica 15 tecnologias a partir dos relatórios V1.0/V1.1. E3 com modelo controlado ou sem LLM não prova inferência real. Grok Bot permanece E0. Não foi feita revisão externa das fontes oficiais neste incremento. E0 para demais entidades não significa inexistência de testes. Curadoria de perfil e nível de evidência são dimensões independentes.
 
Execute `python auditoria/classificar_evidencias_v12.py --out /tmp/agenteia-evidencias`. O CSV contém todas as entidades tecnológicas canônicas e o resumo contabiliza lacunas atuais. O registro JSON é editável por revisão humana com fonte, escopo e limite; o script valida, não inventa evidências.

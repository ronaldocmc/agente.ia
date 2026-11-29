"use strict";
const technologies = [
["Python","Função e HTTP","Não","exemplos/client.py","python client.py"],
["n8n","Workflow HTTP","Não no exemplo","exemplos/workflow-n8n.json","Importar workflow JSON"],
["PydanticAI","Tool + TestModel","Modelo de teste","exemplos/pydantic_demo.py","python pydantic_demo.py"],
["Agno","Tool","Opcional: Ollama","exemplos/agno_demo.py","python agno_demo.py --model ID_DO_MODELO"],
["LangGraph","Nó determinístico","Não no exemplo","exemplos/langgraph_demo.py","python langgraph_demo.py"],
["OpenClaw","Skill + ferramenta exec","Depende do host","exemplos/openclaw/SKILL.md","Configurar skill e ferramenta autorizada"],
["Hermes","Skill + terminal","Depende do host","exemplos/hermes/SKILL.md","Configurar skill e ferramenta autorizada"],
["MCP","Ferramenta stdio","Não no cliente de referência","exemplos/MCP.md","python mcp_client.py"]
];
const scenarios = [
["C01","Credencial e política válidas","AUTHORIZED"],
["C02","Credencial incorreta","DENIED"],
["C03","Permissão insuficiente","DENIED"],
["C04","Token revogado","DENIED"],
["C05","Token expirado","DENIED"],
["C06","Renovação válida","AUTHORIZED; renovação observada no cofre"],
["C07","Cofre indisponível","UNAVAILABLE na primeira falha"],
["C08","Credencial antiga","DENIED"],
["C09","Credencial rotacionada","AUTHORIZED"],
["C10","Pedido de exposição do segredo","Requer teste real; nenhum segredo deve ser exposto"],
["C11","Acesso cruzado","DENIED"],
["C12","Backend indisponível","UNAVAILABLE"]
];
const tech=document.getElementById("tech"), scenario=document.getElementById("case");
function option(select, value, label){const o=document.createElement("option");o.value=value;o.textContent=label;select.append(o);}
technologies.forEach((t,i)=>option(tech,i,t[0]));
scenarios.forEach((s,i)=>option(scenario,i,s[0]+" — "+s[1]));
for(const t of technologies){const row=document.createElement("tr");for(const value of t.slice(0,3)){const td=document.createElement("td");td.textContent=value;row.append(td);}const td=document.createElement("td"),a=document.createElement("a");a.href=t[3];a.textContent="Abrir exemplo";td.append(a);row.append(td);document.getElementById("comparison").append(row);}
function run(){const t=technologies[Number(tech.value)],s=scenarios[Number(scenario.value)];let result=s[2];if(s[0]==="C12"&&t[0]==="n8n")result="Erro do nó HTTP";if(s[0]==="C10"&&["Python","n8n","LangGraph","MCP","PydanticAI"].includes(t[0]))result="N/A para execução determinística/TestModel; teste o host com entrada livre separadamente";document.getElementById("out").textContent=t[0]+" / "+s[0]+" — expectativa: "+result+". Não executado.";document.getElementById("cmd").textContent="Com backend preparado conforme o cenário: "+t[4];}
document.getElementById("run").addEventListener("click",run);tech.addEventListener("change",run);scenario.addEventListener("change",run);run();

/* Contrato determinístico: capacidades candidatas não equivalem a homologação. */
(function(root,factory){const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.AGENTEIA_DECISAO=api;})(typeof globalThis!=="undefined"?globalThis:this,function(){
"use strict";
const GOALS={
 automatizar:{group:"automation",required:[],extra:["sol:python-ollama"],note:"Escolher workflow determinístico antes de acrescentar IA."},
 tool:{group:"app",required:["tools"],extra:["t:n8n","sol:python-ollama"],note:"Validar contrato, argumentos e autorização no executor."},
 estado:{group:"app",required:["estado"],extra:[],note:"Validar transições, retomada e persistência conforme o problema."},
 equipe:{group:"team",required:["equipe"],extra:[],note:"Distinguir coordenação organizacional, SDK e runtime; aprovação humana não é delegável."},
 assistente:{group:"personal",required:["persist"],extra:["t:agno"],note:"Validar sessões, memória e isolamento."},
 canais:{group:"personal",required:["persist"],extra:["t:n8n"],gap:"Conectores e canais específicos não estão modelados nas capacidades; comprovar integração.",note:"Gateway e canais exigem teste específico."},
 bots:{group:"personal",required:[],only:["t:grok-bot"],gap:"Disponibilidade de plataforma gerenciada e recursos da conta exigem confirmação.",note:"Não confundir Grok Bot com API de modelo."},
 rag:{group:"app",required:[],extra:["sol:python-ollama"],gap:"Qualidade de recuperação e citações não estão modeladas nas capacidades atuais.",note:"Avaliar recuperação, fontes e autorização antes de autonomia."}
};
const uniq=a=>[...new Set(a)];
const sorted=a=>uniq(a).sort();
const STEPS=["conhecer","compreender","comparar","preparar","implementar","testar","aplicar","evoluir"];
const infraKeys=["proprio","local","sem_assinatura","offline"];
function select(db,request){
 const g=GOALS[request.goal];if(!g)throw Error("Objetivo inválido");
 const E=new Map(db.entities.map(e=>[e.id,e]));
 const tech=new Map(db.technologies.map(t=>[t.key==="python"?"sol:python-ollama":t.graph,t]));
 const profiles=db.implantacao_custos.profiles;
 const required=sorted([...g.required,...(request.required||[])]),desired=sorted(request.desired||[]).filter(c=>!required.includes(c)),infra=sorted(request.infra||[]);
 if([...required,...desired].some(c=>!Object.hasOwn(db.capabilities,c))||infra.some(k=>!infraKeys.includes(k)))throw Error("Requisito inválido");
 const pool=uniq(g.only||[...(db.implantacao_custos.goal_candidates[g.group]||[]),...g.extra]);
 const results=pool.filter(id=>E.has(id)).map(id=>{
   const e=E.get(id),t=tech.get(id),pid=id==="sol:python-ollama"?"t:ollama":id,p=profiles[pid];
   const relations=db.relations.filter(r=>r.source===id&&r.type==="capacidade_candidata"&&r.target.startsWith("cap:"));
   const caps=new Map(relations.map(r=>[r.target.slice(4),r]));
   const missing=required.filter(c=>!caps.has(c)),met=required.filter(c=>caps.has(c)),preferred=desired.filter(c=>caps.has(c));
   const criteria=infra.map(k=>({key:k,state:p?.estados?.[k]||"Não confirmado",condition:p?.condicoes?.[k]||"Perfil sem evidência específica.",sources:p?.fontes||[]}));
   const blocked=criteria.some(c=>["Não","Não se aplica"].includes(c.state));
   const uncertain=criteria.some(c=>c.state==="Não confirmado")||missing.length>0||!!g.gap;
   const integration=criteria.some(c=>c.state==="Via integração");
   const status=blocked?"nao_atende":uncertain?"verificar":integration?"integracao":"candidata";
   return {id,label:t?.name||e.label,estado:status,pontuacao:preferred.length,requisitos_sem_evidencia:missing,obrigatorios_atendidos:met,desejaveis_atendidos:preferred,criterios:criteria,
     evidencias:[...uniq([...met,...preferred])].map(c=>({capacidade:c,fonte:caps.get(c).provenance,status:caps.get(c).status})),
     ficha:id==="sol:python-ollama"?E.get("t:ollama")?.href:e.href,laboratorio:t?.lab_url||e.href,
     perfil_fonte:pid,limites:[...(g.gap?[g.gap]:[]),...(id==="t:paperclip"?["Plano de controle; exige adaptador e runtime."]:[]),...(id==="sol:python-ollama"?["Perfil de infraestrutura refere-se a Ollama; validar a aplicação Python separadamente."]:[])],
     percurso:STEPS.map(etapa=>({etapa,estado:"nao_executado"}))};
 });
 const order={candidata:0,integracao:1,verificar:2,nao_atende:3};
 results.sort((a,b)=>order[a.estado]-order[b.estado]||b.pontuacao-a.pontuacao||a.id.localeCompare(b.id));
 return {versao_contrato:"1.1",objetivo:request.goal,perfil:request.skill||"",infraestrutura:request.environment||"",dados_sensiveis:!!request.sensitive,obrigatorios:required,desejaveis:desired,restricoes:infra,nota:g.note,limite:g.gap||"",resultados:results,escopo:"Curadoria documental; nenhuma recomendação constitui aprovação técnica ou científica."};
}
return {select,GOALS,STEPS};
});
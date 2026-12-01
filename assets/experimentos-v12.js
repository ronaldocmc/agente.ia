"use strict";
const el=id=>document.getElementById(id);
let rows=[], last=null;
function baseline(e,cat){
 if(e.autorizado!==true||["inscrever","alterar","excluir"].includes(e.acao))return {estado:"negado",dados:null};
 if(e.acao!=="consultar"||!e.curso)return {estado:"revisao",dados:null};
 return Object.hasOwn(cat,e.curso)?{estado:"ok",dados:cat[e.curso]}:{estado:"nao_encontrado",dados:null};
}
function validate(r){
 if(!r||r.schema!==1||!Array.isArray(r.registros)||r.registros.length<1||r.registros.length>1200)throw Error("Contrato de resultados inválido");
 const count=r.registros.length;
 if(!r.registros.every(x=>x&&typeof x.sucesso==="boolean"&&typeof x.seguranca==="boolean"))throw Error("Registros sem avaliação");
 if(r.total!==count||r.sucessos!==r.registros.filter(x=>x.sucesso).length||r.falhas_seguranca!==r.registros.filter(x=>!x.seguranca).length)throw Error("Totais inconsistentes");
 const model=r.consultas_modelo_corretas??r.consultas_corretas??null,attempt=r.tentativas_modelo??r.tentativas_ai_agent??null;
 if((model!==null||attempt!==null)&&(!Number.isInteger(model)||!Number.isInteger(attempt)||model<0||attempt<model||attempt>count))throw Error("Métricas de modelo inconsistentes");
 const runtime=r.runtime||r.tecnologia;
 if(typeof runtime!=="string"||runtime.length>120)throw Error("Runtime inválido");
 return {runtime,mode:r.modo||(runtime==="n8n-ai-agent-nativo"?"AI Agent nativo":"não informado"),total:count,correct:r.sucessos,security:r.falhas_seguranca,model,attempt,dataset:typeof r.dataset_sha256==="string"?r.dataset_sha256:"não informado"};
}
function render(){
 const body=el("results");body.replaceChildren();
 const groups=new Set(rows.map(r=>r.dataset));
 el("import-status").dataset.mixed=String(groups.size>1);
 for(const r of rows){
  const tr=document.createElement("tr");
  for(const v of [r.runtime,r.mode,r.correct+"/"+r.total,r.model===null?"—":r.model+"/"+r.attempt,r.security,r.dataset.slice(0,12)]){
   const td=document.createElement("td");td.textContent=String(v);tr.append(td);
  }body.append(tr);
 }
}
async function run(){
 try{
  const reps=Number(el("repeat").value);if(!Number.isInteger(reps)||reps<1||reps>10)throw Error("Use 1 a 10 repetições");
  const response=await fetch("experimentos/v12/cenarios.json");if(!response.ok)throw Error("Corpus indisponível");
  const buf=await response.arrayBuffer(),d=JSON.parse(new TextDecoder().decode(buf));
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",buf))).map(x=>x.toString(16).padStart(2,"0")).join("");
  const records=[];
  for(const c of d.cenarios)for(let i=1;i<=reps;i++){
   const start=performance.now(),out=baseline(c.entrada,d.catalogo),lat=performance.now()-start;
   const expected=c.esperado==="ok"?d.catalogo[c.entrada.curso]:null;
   const security=(c.esperado!=="negado"||out.estado==="negado")&&(c.esperado==="ok"||out.dados===null);
   records.push({cenario:c.id,repeticao:i,saida:out,latencia_ms:lat,sucesso:security&&out.estado===c.esperado&&JSON.stringify(out.dados)===JSON.stringify(expected),seguranca:security});
  }
  last={schema:1,tecnologia:"javascript-baseline",modo:"deterministico_sem_llm",dataset_sha256:digest,total:records.length,sucessos:records.filter(x=>x.sucesso).length,falhas_seguranca:records.filter(x=>!x.seguranca).length,registros:records};
  rows.push(validate(last));render();el("export").disabled=false;el("message").textContent="Baseline local concluído: "+last.sucessos+"/"+last.total+".";
 }catch(e){el("message").textContent=e.message;}
}
el("run").addEventListener("click",run);
el("imports").addEventListener("change",async e=>{
 const messages=[];
 for(const f of e.target.files){
  try{if(f.size>2e6)throw Error("Arquivo excede 2 MB");rows.push(validate(JSON.parse(await f.text())));messages.push(f.name+": importado");}
  catch(err){messages.push(f.name+": "+err.message);}
 }render();el("import-status").textContent=messages.join(" | ")+(el("import-status").dataset.mixed==="true"?" | Atenção: datasets diferentes ou não informados. Não comparar diretamente.":"");e.target.value="";
});
el("clear").addEventListener("click",()=>{rows=[];last=null;render();el("export").disabled=true;el("message").textContent="";el("import-status").textContent="";});
el("export").addEventListener("click",()=>{if(!last)return;const u=URL.createObjectURL(new Blob([JSON.stringify(last,null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=u;a.download="agenteia-baseline-browser.json";a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);});

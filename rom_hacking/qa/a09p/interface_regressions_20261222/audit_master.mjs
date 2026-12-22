// Auditor editorial de solo lectura. No modifica ni emite textos del inventario.
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';

function inspectMaster(m) {
  if(!Array.isArray(m?.system)||!Array.isArray(m?.narrative?.sections))throw Error("Inventario no reconocido");
  const rows=[];
  for(const section of m.narrative.sections)for(const r of section.entries)rows.push({scope:section.id.startsWith("DLC")?"DLC":"ISO",kind:"narrative",key:[section.id,r[0],r[1],r[2],r[3]],jp:r[6],es:r[7],status:""});
  for(const group of m.system)for(const r of group.entries)rows.push({scope:group.resource.startsWith("base/")?"ISO":"DLC",kind:"system",key:[group.resource,r[0],r[1],r[2]],jp:r[3],es:r[4],status:r[5]});
  const findings=[], widths={};
  const add=(row,type,extra={})=>findings.push({scope:row.scope,kind:row.kind,key:row.key,type,...extra});
  const english=/\b(?:that's right|understand|what the|you are|you have|thank you|i am|i don't|i can't|please|shark|usagi|sammy|counter|next|no data|level up|game over|loading|press start|mission complete)\b/gi;
  const japanese=/[\u3041-\u3096\u30a1-\u30fa\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]{2,}/u;
  function band(r) {
    if(r.kind!=="system")return null;
    const f=r.key[0].split("/").pop().toLowerCase(),field=r.key[2];
    if(f==="senator.dat"&&field==="0")return ["senator_name",23];
    if(f==="magic.dat"&&field==="0")return ["skill_name",20];
    if(f==="char.dat"&&field==="1")return ["class_name",25];
    if(f==="mitem.dat"&&field==="0")return ["item_name",20];
    return null;
  }
  for(const r of rows){
    if(typeof r.es!=="string"||typeof r.jp!=="string")throw Error("Campo de texto ausente: "+r.key.join("/"));
    if(japanese.test(r.es))add(r,r.status==="MARCADOR_CONSERVADO"&&r.jp===r.es?"JP_MARKER_REVIEW":"JP_RESIDUAL_CANDIDATE",{status:r.status});
    const hits=[...new Set([...r.es.matchAll(english)].map(x=>x[0].toUpperCase()))];
    if(hits.length)add(r,"EN_CANDIDATE",{tokens:hits});
    if(r.es.trim()===""&&r.jp.trim()!=="")add(r,"EMPTY_ES_CANDIDATE",{status:r.status});
    // No se asume que % sea texto: solo se compara la secuencia de directivas printf reconocidas.
    const fmt=/%(?:\d+\$)?[-+#0]*(?:\d+|\*)?(?:\.(?:\d+|\*))?(?:hh|ll|[hlLzjt])?[diouxXeEfFgGaAcspn%]/g;
    if(r.kind==="system"&&JSON.stringify(r.jp.match(fmt)||[])!==JSON.stringify(r.es.match(fmt)||[]))add(r,"FORMAT_REVIEW",{source_count:(r.jp.match(fmt)||[]).length,target_count:(r.es.match(fmt)||[]).length});
    const b=band(r);
    if(b){
      const n=[...r.es].length,stat=widths[r.scope+"/"+b[0]]??={records:0,character_screening_limit:b[1],candidates:0,max_chars:0};
      stat.records++;stat.max_chars=Math.max(stat.max_chars,n);
      if(n>b[1]){stat.candidates++;add(r,"WIDTH_SCREEN_CANDIDATE",{category:b[0],characters:n,threshold:b[1]});}
    }
  }
  const base=rows.filter(r=>r.scope==="ISO").length,dlc=rows.length-base;
  const totals={};for(const f of findings)totals[f.type]=(totals[f.type]||0)+1;
  return {version:m.version||null,inventory:{total:rows.length,ISO:base,DLC:dlc,narrative:rows.filter(r=>r.kind==="narrative").length,system:rows.filter(r=>r.kind==="system").length},totals,width_screen:widths,findings,limitations:["Solo inventario editorial; no compara el renderizador ni los archivos finales.","Los límites de caracteres son un cribado, no medidas reales en píxeles ni fallos confirmados.","Los candidatos lingüísticos y de formato requieren revisión contextual."]};
}

function checkEditorialOverlay(master,patches){
  const copy=JSON.parse(JSON.stringify(master));
  let count=0;const changed=new Set();
  for(const p of patches){
    if(!p.before||p.expected_occurrences!==1||typeof p.after!=="string")throw Error("Corrección no acotada");
    const section=copy.narrative.sections.find(s=>s.id===p.section);
    const match=section?.entries.filter(r=>r[0]===p.event&&r[1]===p.resource&&r[2]===p.record&&r[3]===p.offset)||[];
    if(match.length!==1)throw Error("Identidad de registro no única: "+p.section+"/"+p.event+"/"+p.record);
    const row=match[0],original=row[7],n=original.split(p.before).length-1;
    if(n!==p.expected_occurrences)throw Error("La frase esperada no coincide: "+p.section+"/"+p.event+"/"+p.record);
    row[7]=original.replace(p.before,p.after);changed.add([p.section,p.event,p.resource,p.record,p.offset].join("/"));count++;
  }
  // Solo se devuelven métricas; no se exporta ni se modifica el inventario.
  const remaining=inspectMaster(copy);
  return {applied_in_memory:count,unique_records:changed.size,remaining_english_candidates:remaining.totals.EN_CANDIDATE||0,inventory_preserved:remaining.inventory.total===inspectMaster(master).inventory.total,source_not_modified:true};
}

export {inspectMaster,checkEditorialOverlay};
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  if(!process.argv[2]){console.error('Uso: node audit_master.mjs master.json [correcciones.json]');process.exit(2);}
  const master=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
  const result=inspectMaster(master);
  if(process.argv[3])result.editorial_validation=checkEditorialOverlay(master,JSON.parse(fs.readFileSync(process.argv[3],'utf8')).patches);
  console.log(JSON.stringify(result,null,2));
}

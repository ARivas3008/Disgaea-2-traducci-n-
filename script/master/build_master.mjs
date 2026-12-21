// Reproduce V91-P03 using Node.js. Run from repository root.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
const ref="78b7bb58cddabf55a261a03fac6458ade3575ab2";
const pinned=[
  {
    "path": "script/DISGAEA2_Game_Script_JP_DLC.txt",
    "blob_sha": "432745937bc609b6cb23f56b2adc2e2eda58ac2f"
  },
  {
    "path": "translation/es/revision/DISGAEA2_Game_Script_ES_DLC_V91_P03.txt",
    "blob_sha": "3b5d31737f1eb0dda6c0c8e966b0dd888c729880"
  },
  {
    "path": "translation/es/system/v90/SISTEMA_ES_V90_P05_A1.tsv",
    "blob_sha": "62b8097c70f31252d4384d9d3550d4cf40b1a461"
  },
  {
    "path": "translation/es/system/v91/SISTEMA_ES_V91_P03_A2.tsv",
    "blob_sha": "d8d017103fdf2e75261c1d4e153618b0043f0e59"
  },
  {
    "path": "translation/es/system/v91/SISTEMA_ES_V91_P03_B.tsv",
    "blob_sha": "453a3136da981635bd3b28171585886a8f53ef9b"
  },
  {
    "path": "translation/es/system/v90/SISTEMA_ES_V90_P06_C.tsv",
    "blob_sha": "0f78b55cd6516e0e43a16cfbddcf1f2e8edae256"
  }
];
function build(src,ref){
 const ck=(v,m)=>{if(!v)throw Error(m)};
 const parse=(s,i)=>{const h=[...s.matchAll(/^={72}\n\[([^\]\n]+)\] ([^\n]+)\n={72}\n/gm)];const re=i===0?/^［イベントID (\d+)｜([^｜\n]+)｜レコード (\d+)｜(0x[0-9A-Fa-f]+)｜([^\n]+)］$/gm:/^\[Evento (\d+) \| ([^|\n]+) \| registro (\d+) \| (0x[0-9A-Fa-f]+) \| ([^\n]+)\]$/gm;return {prefix:s.slice(0,h[0].index),sections:h.map((x,j)=>{const body=s.slice(x.index+x[0].length,h[j+1]?.index??s.length),b=[...body.matchAll(re)];return {id:x[1],title:x[2],heading:x[0],prefix:body.slice(0,b[0]?.index??body.length),entries:b.map((z,k)=>({key:z.slice(1,5),variant:z[5],header:z[0],text:body.slice(z.index+z[0].length,b[k+1]?.index??body.length)}))}})}};
 const [jp,es]=src.slice(0,2).map((x,i)=>parse(x.text,i));ck(jp.sections.length===154&&es.sections.length===154,"section count");
 const ids=new Set(),sysIds=new Set(),groups=new Map(),statuses={},marker=/[＄＃§￥㍉①②③④⑤⑥⑦⑧⑨⑩⑪⑫□△○×]/g;let base=0,dlc=0,empty=0,sbase=0,sdlc=0;
 const sections=jp.sections.map((j,i)=>{const e=es.sections[i];ck(j.id===e.id&&j.entries.length===e.entries.length,"section mismatch "+j.id);if(!j.entries.length)empty++;const scope=j.id.startsWith("DLC")?"dlc":"base";return {id:j.id,scope,title:{jp:j.title,es:e.title},heading:{jp:j.heading,es:e.heading},prefix:{jp:j.prefix,es:e.prefix},entries:j.entries.map((b,k)=>{const a=e.entries[k],id="N:"+b.key.join("|");ck(b.key.join("|")===a.key.join("|")&&!ids.has(id),"key "+id);ids.add(id);ck((b.text.match(marker)||[]).join("")===(a.text.match(marker)||[]).join(""),"marker "+id);if(scope==="base")base++;else dlc++;return {id,event_id:b.key[0],resource:b.key[1],record:b.key[2],offset:b.key[3],variant:{jp:b.variant,es:a.variant},header:{jp:b.header,es:a.header},text:{jp:b.text,es:a.text}}})}});
 for(const [i,l] of ["jp","es"].entries())ck((i===0?jp:es).prefix+sections.map(s=>s.heading[l]+s.prefix[l]+s.entries.map(e=>e.header[l]+e.text[l]).join("")).join("")===src[i].text,"narrative roundtrip");
 const system_sources=[];for(let i=2;i<src.length;i++){const ls=src[i].text.split("\n"),header=ls.shift(),trailing_lf=ls.at(-1)==="";if(trailing_lf)ls.pop();ck(header==="recurso\tregistro\tcampo\toffset\tjapones\tespanol_editorial\testado"&&ls.length===[2261,1292,1450,1105][i-2],"TSV layout");system_sources.push({source_index:i,header,trailing_lf,rows:ls.length});for(const [k,line] of ls.entries()){const r=line.split("\t"),[resource,record,field,offset,j,e,state]=r,id="S:"+r.slice(0,4).join("|");ck(r.length===7&&j&&e&&!sysIds.has(id),"system "+id);sysIds.add(id);const scope=resource.startsWith("base/")?"base":"dlc";if(scope==="base")sbase++;else sdlc++;statuses[state]=(statuses[state]||0)+1;if(!groups.has(resource))groups.set(resource,{resource,scope,entries:[]});groups.get(resource).entries.push({id,record,field,offset,text:{jp:j,es:e},source_status:state,source_index:i,source_line:k+2})}}
 const system=[...groups.values()].sort((a,b)=>Number(a.scope==="dlc")-Number(b.scope==="dlc")||(a.resource<b.resource?-1:1));for(const s of system_sources){const rows=system.flatMap(g=>g.entries.filter(e=>e.source_index===s.source_index).map(e=>({resource:g.resource,...e}))).sort((a,b)=>a.source_line-b.source_line);ck(s.header+"\n"+rows.map(e=>[e.resource,e.record,e.field,e.offset,e.text.jp,e.text.es,e.source_status].join("\t")).join("\n")+(s.trailing_lf?"\n":"")===src[s.source_index].text,"system roundtrip")}
 // Terminology regression gate A09P: verify master at generation time.
 const termKeys=[
  ["base/magic.dat","223","0","Gran explosión de Conejo"],
  ["base/mitem.dat","492","0","Diario ilustrado de Conejo"],
  ["base/mitem.dat","492","1","Otros · Diario de las luchas de Conejo"],
  ["00/magic.dat","223","0","El conejo y el tiburón"]
 ];
 for(const [resource,record,field,expected] of termKeys){
  const r=groups.get(resource)?.entries.find(e=>e.record===record&&e.field===field);
  ck(r?.text.es===expected,"Terminología inconsistente: "+[resource,record,field].join("|"));
 }
 const forbidden=/\b(?:Usagi|Sammy|Shark)\b/i;
 for(const g of system)for(const e of g.entries)ck(!forbidden.test(e.text.es),"Terminología no canónica: "+e.id);
 for(const s of sections)for(const e of s.entries)ck(!forbidden.test(e.text.es),"Terminología no canónica: "+e.id);
 ck(base===1584&&dlc===120&&sysIds.size===6108&&empty===13,"counts");
 const counts={total:7812,narrative:1704,narrative_base:base,narrative_dlc:dlc,sections:154,sections_without_confirmed_block:empty,system:6108,system_base:sbase,system_dlc:sdlc,system_resources:system.length,selected_narrative_marker_order_differences:0,source_status_counts:statuses};
 const master={schema:"disgaea2.game-script-master/1",version:"V91-P03",game:"ULJS00183",source_commit:ref,scope:"Recovered editorial inventory; not certified native reinsertion or exhaustive coverage of game assets.",sources:src.map(({path,blob_sha})=>({path,blob_sha})),counts,narrative:{prefix:{jp:jp.prefix,es:es.prefix},sections},system_sources,system};
 const files={};for(const l of ["jp","es"]){const es=l==="es",bar="=".repeat(72);const top=es?"DISGAEA 2 PORTABLE — GAME SCRIPT MAESTRO ESPAÑOL":"魔界戦記ディスガイア２ PORTABLE — 日本語マスタースクリプト",info=es?"Inventario editorial recuperado. No es un formato de reinserción binaria. Las atribuciones y los estados de origen se conservan.":"抽出済み編集用インベントリ。バイナリ再挿入用形式ではない。話者推定・原資料の状態を保持。";let out=top+"\nV91-P03 | ULJS00183 | 1704 + 6108 = 7812\n"+info+"\n\n"+src[es?1:0].text+"\n\n"+bar+"\n"+(es?"SISTEMA E INTERFAZ":"システム・インターフェース")+" (6108)\n"+bar+"\n";let scope="";for(const g of system){if(scope!==g.scope){scope=g.scope;out+="\n"+bar+"\n"+(scope==="base"?(es?"JUEGO BASE":"本編"):"DLC")+"\n"+bar+"\n"}out+="\n"+bar+"\n["+g.resource+"] ("+g.entries.length+")\n"+bar+"\n";for(const e of g.entries)out+="["+(es?"Registro":"レコード")+" "+e.record+" | "+(es?"campo":"フィールド")+" "+e.field+" | "+e.offset+" | "+(es?"estado de origen":"原資料状態")+": "+e.source_status+"]\n"+e.text[l]+"\n\n"}files[es?"GAME_SCRIPT_ES_MASTER.txt":"GAME_SCRIPT_JP_MASTER.txt"]=out}
 const compact={schema:"disgaea2.game-script-master/1-compact",version:master.version,game:master.game,source_commit:ref,scope:"Recovered editorial inventory, not native reinsertion.",sources:master.sources,counts,languages:["jp","es"],narrative_columns:["event_id","resource","record","offset","variant_jp","variant_es","text_jp","text_es"],system_columns:["record","field","offset","text_jp","text_es","source_status","source_index","source_line"],narrative:{prefix:[jp.prefix,es.prefix],sections:sections.map(s=>({id:s.id,title:[s.title.jp,s.title.es],prefix:[s.prefix.jp,s.prefix.es],entries:s.entries.map(e=>[e.event_id,e.resource,e.record,e.offset,e.variant.jp,e.variant.es,e.text.jp,e.text.es])}))},system_sources,system:system.map(g=>({resource:g.resource,entries:g.entries.map(e=>[e.record,e.field,e.offset,e.text.jp,e.text.es,e.source_status,e.source_index,e.source_line])}))};
 files["GAME_SCRIPT_MASTER.json"]=JSON.stringify(compact)+"\n";
 files["QA_MASTER.json"]=JSON.stringify({version:master.version,source_commit:ref,counts,checks:{narrative_source_roundtrip_exact:2,system_source_roundtrip_exact:4,unique_narrative_ids:ids.size,unique_system_ids:sysIds.size,section_order_matches:true,selected_marker_order_matches:true,source_text_edited:true,runtime_certified:false},sources:master.sources,output_character_counts:Object.fromEntries(Object.entries(files).map(([p,s])=>[p,s.length]))},null,2)+"\n";return files;
}
const root=process.argv[2]||".";const dest=process.argv[3]||"script/master";
const sources=pinned.map(s=>{const b=fs.readFileSync(path.join(root,s.path));const sha=crypto.createHash("sha1").update("blob "+b.length+"\0").update(b).digest("hex");if(sha!==s.blob_sha)throw Error("Source blob mismatch: "+s.path);return {...s,text:b.toString("utf8")}});
const files=build(sources,ref);fs.mkdirSync(dest,{recursive:true});for(const [p,s] of Object.entries(files))fs.writeFileSync(path.join(dest,p),s,"utf8");console.log(files["QA_MASTER.json"]);

// Node.js 18+. Read-only audit of already extracted, correctly bounded Japanese DLC talk00.dat files.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
function targets(text){return text.replace(/^\uFEFF/,"").trim().split(/\r?\n/).slice(1).map(l=>{const [section,pack,event,record,offset,lines]=l.split(",");return {section,pack,event:+event,record:+record,offset:+offset,lines:+lines}})}
function parseTalk(bytes){const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);if(bytes.length<8)throw Error("Cabecera incompleta");const n=v.getUint32(0,true),m=v.getUint32(4,true),base=8+32*n;if(!n||n!==m||base>bytes.length)throw Error("Cabecera incompatible");const rs=[];for(let i=0;i<n;i++){const p=8+32*i,off=base+v.getUint32(p,true),end=i+1<n?base+v.getUint32(p+32,true):bytes.length,na=v.getUint16(p+12,true),nb=v.getUint16(p+14,true);if(na>4||nb>4||off<base||off>end||end>bytes.length)throw Error("Registro invalido "+i);const a=[],b=[];for(let k=0;k<4;k++){const x=v.getUint16(p+16+2*k,true),y=v.getUint16(p+24+2*k,true);if(k<na){if(!x)throw Error("Flag A cero "+i);a.push(x)}else if(x)throw Error("Relleno A "+i);if(k<nb){if(!y)throw Error("Flag B cero "+i);b.push(y)}else if(y)throw Error("Relleno B "+i)}if(a.some(x=>b.includes(x)))throw Error("Interseccion A/B "+i);rs.push({record:i,event:v.getUint32(p+4,true),secondary:v.getUint32(p+8,true),offset:off,end,a,b});}return rs}
function check(t,rs){const r=rs[t.record];return !!r&&r.event===t.event&&r.offset===t.offset&&r.end>r.offset}
const args=process.argv.slice(2);
if(args.length<2){console.error('Uso: node tools/verificar_dlc_v15.mjs SALIDA revision1/talk00.dat [revision2/talk00.dat ...]');process.exit(2)}
const [out,...files]=args;
const expected=targets(fs.readFileSync(new URL('../mapping/DISGAEA2_DLC_section_map.csv',import.meta.url),'utf8'));
if(expected.length!==120||new Set(expected.map(t=>[t.section,t.record,t.event,t.offset].join('|'))).size!==120)throw Error('Mapa DLC invalido');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
fs.mkdirSync(out,{recursive:true});
let all=[],summary=[],covered=new Set();
for(const file of files){
 const raw=fs.readFileSync(file),sha=hash(raw),rs=parseTalk(raw);
 const hits=expected.filter(t=>check(t,rs));
 summary.push({file,sha256:sha,bytes:raw.length,records:rs.length,exactos:hits.length,pendientes:120-hits.length});
 for(const t of expected){const r=rs[t.record],ok=check(t,rs);if(ok)covered.add(t.record);
 all.push([file,sha,t.section,t.pack,t.record,t.event,'0x'+t.offset.toString(16),ok?'COINCIDENCIA_BINARIA_ESTRUCTURAL':'NO_COINCIDE',r?.event??'',r?'0x'+r.offset.toString(16):'',ok?r.a.join(','):'',ok?r.b.join(','):'',ok?r.secondary:'',ok?r.end-r.offset:'',ok?hash(raw.subarray(r.offset,r.end)):'']);}
}
const header='revision\tsha256_archivo\tseccion\tpack_referencia\tregistro\tevento_esperado\toffset_esperado\testado\tevento_observado\toffset_observado\tlista_A\tlista_B\tclave_secundaria\tlongitud\tsha256_bloque';
fs.writeFileSync(path.join(out,'DLC_COBERTURA_BINARIA.tsv'),header+'\n'+all.map(r=>r.map(x=>String(x).replace(/[\t\r\n]/g,' ')).join('\t')).join('\n')+'\n');
const result={revisiones:summary,union_exactos:covered.size,revision_canonica_completa:summary.some(x=>x.exactos===120),pendientes_union:120-covered.size,alcance:'Coincidencia estructural, no autenticidad del origen ni semantica de activacion. Requiere talk00.dat completo con limites correctos.'};
fs.writeFileSync(path.join(out,'DLC_COBERTURA_RESUMEN.json'),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result,null,2));
if(!result.revision_canonica_completa)process.exitCode=1;

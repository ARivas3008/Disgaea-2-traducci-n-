// Reproduce static MIPS checks with Node.js from the repo root.
// No PSP emulation, no claim of runtime or executable validation.
const fs=require("node:fs"), assert=require("node:assert/strict");
const src=fs.readFileSync("rom_hacking/v94_rc03/probe_proportional_runtime.py","utf8");
const hook=Buffer.from(src.match(/HOOK=bytes.fromhex\(([\s\S]*?)\)/)[1].match(/[0-9a-f]{8,}/g).join(""),"hex");
const words=Array.from({length:18},(_,i)=>hook.readUInt32LE(i*4));
const cave=0x08801000,site=0x088a9d1c;
assert.equal(hook.length,72);
assert.equal(require("node:crypto").createHash("sha256").update(hook).digest("hex"),"1a4329aef856794757e78e0aeb58e734909da824a3d7e99869dc6fa18bf38a02");
function run(lead,trail,high,ptr,orig,cursor){
  let r=new Uint32Array(32);r[18]=lead;r[17]=trail;r[21]=cursor;r[29]=0x09fff000;
  let ip=0,pending=null,reads=[];
  for(let step=0;step<30;step++){
    const w=words[ip],op=w>>>26,rs=(w>>>21)&31,rt=(w>>>16)&31,rd=(w>>>11)&31,sa=(w>>>6)&31,fn=w&63,imm=w&65535,simm=imm>=32768?imm-65536:imm;
    let next=ip+1,branch=null;
    switch(op){
      case 0:if(fn===0)r[rd]=r[rt]<<sa;else if(fn===2)r[rd]=r[rt]>>>sa;else if(fn===33)r[rd]=r[rs]+r[rt];else if(fn===35)r[rd]=r[rs]-r[rt];else throw Error("fn");break;
      case 9:r[rt]=r[rs]+simm;break;
      case 15:r[rt]=imm<<16;break;
      case 35:{const a=(r[rs]+simm)>>>0;if(a===0x09fff1c8)r[rt]=orig;else if(a===0x08c55bc8)r[rt]=ptr;else throw Error("lw");break;}
      case 37:{const a=(r[rs]+simm)>>>0;reads.push(a);assert.equal(a,(ptr+2*(0x2360+trail))>>>0);assert.notEqual(ptr,0);r[rt]=(high<<8)|3;break;}
      case 11:r[rt]=r[rs]<(simm>>>0)?1:0;break;
      case 4:case 5:branch=((r[rs]===r[rt])===(op===4))?ip+1+simm:ip+2;break;
      case 2:branch=(((cave+4*ip+4)&0xf0000000)|((w&0x3ffffff)<<2));branch=branch===site+8?999:(branch-cave)/4;break;
      default:throw Error("op "+op);
    }
    r[0]=0;if(pending!==null){next=pending;assert.equal(branch,null);}pending=branch;
    if(next===999)return {cursor:r[21],reads};ip=next;
  }
  throw Error("loop");
}
let cases=0;
for(const lead of [0,0x81,0xe0,0xef,0xf0,0xf1,0xff])
for(const trail of [0x40,0x7e,0x80,0xbb])
for(let high=0;high<256;high++)
for(const ptr of [0,0x09640d00]){
  const result=run(lead,trail,high,ptr,15,100);
  const expected=lead===0xf0&&ptr&&high<15?15-high:15;
  assert.equal(result.cursor,100+expected);assert.equal(result.reads.length,Number(lead===0xf0&&!!ptr));cases++;
}
const plan=JSON.parse(fs.readFileSync("rom_hacking/v92_p05_event101/EVENT101_PLAN.json","utf8"));
const n=plan.groups.reduce((s,g)=>s+Array.from(g.es).length,0);
const jp=plan.groups.reduce((s,g)=>s+g.jp.reduce((a,t)=>a+Array.from(t).length*2+2,0),0);
assert.equal(plan.groups.length,35);assert.equal(n,2328);assert.equal(jp,2082);
const min=2774-jp+2*n+2*35;assert.equal(min,5418);
console.log(JSON.stringify({cases,passed:cases,minimum_record_bytes:min,minimum_growth:min-2774,minimum_deficit:min-2774-619,runtime:false},null,2));

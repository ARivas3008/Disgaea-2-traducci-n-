function compose(a,base,f){
f.need(a.w===996&&a.h===114&&base.w===512&&base.h===256,"dimensions");
const bg=[63,88,116,0],native=new Uint8Array(332*38*4);let nonuniform=0;
for(let y=0;y<38;y++)for(let x=0;x<332;x++){const hist=new Map(),center=f.u32(a.r,((y*3+1)*a.w+x*3+1)*4);for(let dy=0;dy<3;dy++)for(let dx=0;dx<3;dx++){let k=f.u32(a.r,((y*3+dy)*a.w+x*3+dx)*4);hist.set(k,(hist.get(k)||0)+1)}if(hist.size>1)nonuniform++;const k=[...hist].sort((a,b)=>b[1]-a[1]||(b[0]===center?1:0)-(a[0]===center?1:0))[0][0];native.set((k&255)===0?bg:[k>>>24,k>>>16&255,k>>>8&255,k&255],(y*332+x)*4)}
let lo=332,hi=-1;for(let y=0;y<38;y++)for(let x=0;x<332;x++)if(native[(y*332+x)*4+3]){lo=Math.min(lo,x);hi=Math.max(hi,x)}
let W=hi-lo+1,x0=511-W,out=base.r.slice(),crop=new Uint8Array(W*38*4);f.need(x0>=0&&x0<256,"placement");
let collisions=0;for(let y=218;y<256;y++)for(let x=x0;x<256;x++)if(base.r[(y*512+x)*4+3])collisions++;f.need(collisions===0,"occupied area");
for(let y=0;y<38;y++){for(let x=256;x<512;x++)out.set(bg,((y+218)*512+x)*4);for(let x=0;x<W;x++){let p=(y*332+x+lo)*4,q=(y*W+x)*4,v=native.subarray(p,p+4);crop.set(v,q);if(v[3])out.set(v,((y+218)*512+x0+x)*4)}}
let changed=0,outside=0;for(let y=0;y<256;y++)for(let x=0;x<512;x++){let p=(y*512+x)*4;if(out.slice(p,p+4).some((v,i)=>v!==base.r[p+i])){changed++;if(y<218||x<x0)outside++}}
f.need(outside===0,"outside");return {out,crop,W,x0,lo,hi,nonuniform,collisions,changed,outside}}

if(typeof module!=="undefined")module.exports={compose};

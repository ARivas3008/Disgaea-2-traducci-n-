function revise5(r,f){
const pal=[],lookup=new Map(),src=Array.from({length:38},()=>Array(256).fill(0));
for(let y=0;y<38;y++)for(let x=0;x<256;x++){let p=((y+218)*512+x+256)*4,k=f.u32(r,p);if(!lookup.has(k)){lookup.set(k,pal.length);pal.push([...r.slice(p,p+4)])}src[y][x]=lookup.get(k)}
f.need(pal.length===15&&pal[0][3]===0,"palette");
// Cut individual letters along row-wise seams. Cost favors transparent / outer-edge pixels, not letter fill.
function seam(center,lo,hi){let dp=[],back=[];for(let y=0;y<38;y++){dp[y]=[];back[y]=[];for(let x=lo;x<=hi;x++){let a=src[y][x-1],b=src[y][x],cost=(a===0||b===0?0:a<=3||b<=3?3:12)+Math.abs(x-center)*.35;if(!y){dp[y][x]=cost;continue}let best=1e9,bx=x;for(let z=Math.max(lo,x-2);z<=Math.min(hi,x+2);z++){let v=dp[y-1][z]+Math.abs(z-x)*.5;if(v<best){best=v;bx=z}}dp[y][x]=best+cost;back[y][x]=bx}}let x=lo;for(let j=lo;j<=hi;j++)if(dp[37][j]<dp[37][x])x=j;let s=[];for(let y=37;y>=0;y--){s[y]=x;x=back[y][x]}return s}
const S={ch:seam(173,169,176),ha:seam(196,194,201),ai:seam(219,215,221),in:seam(230,227,233),co:seam(26,23,29),ol:seam(48,45,51),lo:seam(65,62,68),or:seam(91,88,94)};
function trim(a){let lo=a[0].length,hi=-1;for(let row of a)for(let i=0;i<row.length;i++)if(row[i]){lo=Math.min(lo,i);hi=Math.max(hi,i)}f.need(hi>=lo,"empty");return a.map(row=>row.slice(lo,hi+1))}
function glyph(l,u){return trim(src.map((row,y)=>row.map((v,x)=>x>=(Array.isArray(l)?l[y]:l)&&x<(Array.isArray(u)?u[y]:u)?v:0)))}
const G={C:glyph(150,S.ch),A:glyph(S.ha,S.ai),N:glyph(S.in,256),I:glyph(S.ai,S.in),L:glyph(S.ol,S.lo),O:glyph(S.co,S.ol),R:glyph(S.or,115),H:glyph(S.ch,S.ha)};
const H=38;
function bbox(a){let lo=H,hi=-1;for(let y=0;y<H;y++)if(a[y].some(Boolean)){lo=Math.min(lo,y);hi=y}return [lo,hi]}
// Reconstruct only D and E. Preserve the original row-wise bevel/ink sequence.
let O=G.O,R=G.R,L=G.L,ow=O[0].length;
const rowInk=y=>{let count=new Map();for(let v of src[y])if(v>=4)count.set(v,(count.get(v)||0)+1);return [...count].sort((a,b)=>b[1]-a[1])[0]?.[0]||3};
// A single continuous D stem: the outer edge and inner edge of L, the right bowl of O.
G.D=Array.from({length:H},(_,y)=>{
 let row=Array(ow).fill(0);if(y<=0||y>=37)return row;
 if(y<=8){let rr=R[y];for(let x=0;x<ow;x++)row[x]=rr[Math.min(rr.length-1,Math.floor(x*rr.length/ow))];return row;}
 if(y>=30){let oo=O[y],l=oo.findIndex(Boolean),h=oo.findLastIndex(Boolean);if(l<0)return row;let a=y===36?5:y===35?2:1;let leftEdge=L[Math.min(y,35)].slice(0,4).filter(Boolean);for(let x=a;x<=h;x++)row[x]=x<l?(leftEdge[x-a]||oo[l+Math.min(x-a,Math.max(0,h-l))]):oo[x];return row;}
 for(let x=0;x<Math.min(11,ow);x++)row[x]=L[y][x]||0;
 for(let x=12;x<ow;x++)row[x]=O[y][x];
 if(y===9||y===10||y>=27){let k=rowInk(y);let hi=row.findLastIndex(Boolean);for(let x=7;x<hi;x++)if(x<12||!row[x])row[x]=k; }
 return row;
});
// E: same stem and bottom as L; construct upper and middle terminals with
// native R and H horizontal profiles, preserving their row-specific contrast.
const ew=22;
G.E=Array.from({length:H},(_,y)=>{
 let row=Array(ew).fill(0),l=L[y];
 for(let x=0;x<l.length;x++)row[x]=l[x];
 if(y>=1&&y<=9){let rr=R[y];let desired=[0,17,20,21,22,22,21,20,18,15][y];for(let x=0;x<desired;x++)row[x]=rr[Math.floor(x*rr.length/desired)]||0;for(let x=desired;x<ew;x++)row[x]=0;}
 if(y>=14&&y<=22){let hh=G.H[y],desired=[13,16,17,18,18,18,17,16,13][y-14],k=rowInk(y);for(let x=7;x<desired;x++){let v=hh[12+Math.floor((x-7)*8/Math.max(1,desired-7))];row[x]=v||k}if(desired<ew){row[desired-1]=3;if(desired<ew-1)row[desired]=1}}
 if(y>=26&&y<=35){let old=l.slice(9),n=ew-9;for(let x=0;x<n;x++)row[9+x]=old[Math.min(old.length-1,Math.floor(x*old.length/n))]||0}
 return row;
});
// Retain native borders instead of drawing a second outline. Repair isolated edge gaps on new D/E only.
function repair(a){let o=a.map(row=>row.slice());for(let y=1;y<H-1;y++)for(let x=1;x<a[y].length-1;x++)if(!a[y][x]&&a[y][x-1]&&a[y][x+1]&&a[y-1][x]&&a[y+1][x])o[y][x]=a[y][x-1]===a[y][x+1]?a[y][x-1]:3;return trim(o)}
G.D=repair(G.D);G.E=repair(G.E);

// Preserve the existing A pixels, widen only its cell to recover the clipped left foot.
// Source A starts at x=196; left foot touches the H in the original atlas.
let fixedA=G.A.map(row=>[0,0,0,0,...row]);
const starts={27:195,28:194,29:194,30:193,31:193,32:192,33:192,34:192,35:192,36:192};
for(let y=27;y<=36;y++){
 let row=fixedA[y],start=starts[y],end=[199,199,201,201,201,201,200,199,197,195][y-27];
 for(let x=start;x<=end;x++)if(!row[x-192])row[x-192]=src[y][x];
 // The original H shares the left edge here. Restore only that exposed edge with the native outline/shadow colors.
 row[start-192]=y===36?2:1;
 if(start+1<=end)row[start+1-192]=y===36?4:4;
}
G.A=fixedA;

const tokens=[..."CADENADE"], widths=tokens.map(t=>G[t][0].length);
function layout(W,ws,space){let a=Array.from({length:H},()=>Array(W).fill(0)),x=1;for(let i=0;i<tokens.length;i++){let g=G[tokens[i]],n=ws[i];for(let y=0;y<H;y++)for(let j=0;j<n;j++){let v=g[y][Math.min(g[y].length-1,Math.floor((j+.5)*g[y].length/n))];if(v)a[y][x+j]=v}x+=n+(i===5?space:0)}return {a,x}}
const nativeWidth=widths.reduce((a,b)=>a+b,0)+7,native=layout(nativeWidth,widths,5);
// Fit first cell only. Native COLOR cell is copied intact, no new edge or color.
let fit=widths.map(w=>Math.floor(w*121/widths.reduce((a,b)=>a+b,0)));let rem=121-fit.reduce((a,b)=>a+b,0);for(let i=0;rem>0;i=(i+1)%fit.length,rem--)fit[i]++;
const compact=layout(128,fit,4);f.need(compact.x<=128,"cell overflow");
const out=r.slice(),crop=new Uint8Array(256*H*4),guide=new Uint8Array((nativeWidth+128)*H*4);
for(let y=0;y<H;y++)for(let x=0;x<256;x++){let v=x<128?compact.a[y][x]:src[y][x-128];crop.set(pal[v],(y*256+x)*4);out.set(pal[v],((y+218)*512+x+256)*4)}
for(let y=0;y<H;y++)for(let x=0;x<nativeWidth+128;x++){let v=x<nativeWidth?native.a[y][x]:src[y][x-nativeWidth];guide.set(pal[v],(y*(nativeWidth+128)+x)*4)}
for(let y=0;y<H;y++)for(let x=0;x<128;x++){let p=((y+218)*512+x+256)*4;f.need(r.slice(p,p+4).every((v,j)=>v===out[p+512+j]),"COLOR copy")}
return {out,crop,guide,guideWidth:nativeWidth+128,widths,fit,G,bounds:Object.fromEntries(Object.entries(G).map(([k,a])=>[k,[a[0].length,...bbox(a)]]))}}

if(typeof module!=="undefined")module.exports={revise5};

function revise4(r,f){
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
// Replace only the left part of O by the actual original vertical stem of I.
// The top/bottom connecting material is sampled from R/L, row by row, with native tones.
let O=G.O,I=G.I,R=G.R,L=G.L,ow=O[0].length,iw=I[0].length;
let mid=Math.floor(ow*.48), top=bbox(O)[0],bottom=bbox(O)[1];
G.D=Array.from({length:H},(_,y)=>{let row=O[y].slice(),stem=I[y],k=stem.filter(v=>v>=4);let fill=k[Math.floor(k.length/2)]||0;for(let x=0;x<mid;x++)row[x]=x<iw?stem[x]:0;if(y>=top+2&&y<=top+8||y>=bottom-8&&y<=bottom-2){let rr=y<19?R[y]:L[y],valid=rr.filter(v=>v>=4);let a=Math.max(0,iw-3);for(let x=a;x<mid+3&&x<ow;x++){if(!row[x]||row[x]<=3)row[x]=valid.length?valid[Math.min(valid.length-1,Math.floor((x-a)*valid.length/Math.max(1,mid+3-a)))]:fill}}
return row});
// E uses the original L body, top bar of R, and the actual H crossbar.
let lw=L[0].length,ew=Math.max(lw,19);
G.E=Array.from({length:H},(_,y)=>{let row=Array(ew).fill(0);row.splice(0,lw,...L[y]);if(y>=1&&y<=9){let rr=R[y];for(let x=0;x<Math.min(ew,rr.length);x++)if(rr[x])row[x]=rr[x];if(y>=6){for(let x=12;x<ew;x++)row[x]=0;}}if(y>=14&&y<=23){let h=G.H[y],w=h.length,center=Math.floor(w/2),off=7;for(let x=off;x<Math.min(ew-3,off+10);x++){let z=center-4+x-off,v=h[z]||0;if(v)row[x]=v} }return row});
// Retain native borders instead of drawing a second outline. Repair isolated edge gaps on new D/E only.
function repair(a){let o=a.map(row=>row.slice());for(let y=1;y<H-1;y++)for(let x=1;x<a[y].length-1;x++)if(!a[y][x]&&a[y][x-1]&&a[y][x+1]&&a[y-1][x]&&a[y+1][x])o[y][x]=a[y][x-1]===a[y][x+1]?a[y][x-1]:3;return trim(o)}
G.D=repair(G.D);G.E=repair(G.E);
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

if(typeof module!=="undefined")module.exports={revise4};

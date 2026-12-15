function revise3(r,f){
const pal=[],lookup=new Map(),src=Array.from({length:38},()=>Array(256).fill(0));
for(let y=0;y<38;y++)for(let x=0;x<256;x++){let p=((y+218)*512+x+256)*4,k=f.u32(r,p);if(!lookup.has(k)){lookup.set(k,pal.length);pal.push([...r.slice(p,p+4)])}src[y][x]=lookup.get(k)}
f.need(pal.length===15&&pal[0][3]===0,"source native palette");
const H=38;
function glyph(x0,x1){let a=src.map(row=>row.slice(x0,x1).map(v=>v>=7?v:0));return trim(a)}
function trim(a){let lo=a[0].length,hi=-1;for(let row of a)for(let i=0;i<row.length;i++)if(row[i]){lo=Math.min(lo,i);hi=Math.max(hi,i)}f.need(hi>=lo,"empty glyph");return a.map(row=>row.slice(lo,hi+1))}
let G={C:glyph(4,25),O:glyph(25,48),L:glyph(49,66),R:glyph(92,114),A:glyph(196,218),N:glyph(231,255)};
function stretch(a,w){return a.map(row=>Array.from({length:w},(_,x)=>row[Math.min(row.length-1,Math.floor((x+.5)*row.length/w))]))}
function ink(y){let hist=new Map();for(let x=0;x<256;x++){let v=src[y][x];if(v>=7)hist.set(v,(hist.get(v)||0)+1)}return [...hist].sort((a,b)=>b[1]-a[1])[0]?.[0]||7}

let O=G.O,L=G.L,first=O.findIndex(row=>row.some(Boolean)),last=O.findLastIndex(row=>row.some(Boolean)),mid=Math.floor(O[0].length/2);
G.D=O.map((row,y)=>{let a=Array(row.length).fill(0);if(y<first||y>last)return a;let k=ink(y),hi=row.findLastIndex(Boolean);if(y===first)hi=Math.max(hi,mid+1);if(y===first+1)hi=Math.max(hi,mid+3);let stem=y===first||y===last?3:5;for(let x=0;x<stem;x++)a[x]=k;for(let x=mid;x<row.length;x++)a[x]=row[x];if(y<first+5||y>last-5)for(let x=0;x<=hi;x++)a[x]=row[x]||k;return a});
let top=L.findIndex(row=>row.some(Boolean));G.E=L.map((row,y)=>{let a=row.slice(),k=ink(y),s=row.findIndex(Boolean);if(s<0)return a;let width=y>=top&&y<=top+4?[13,15,16,15,13][y-top]:y>=top+13&&y<=top+17?[9,12,13,12,9][y-top-13]:0;for(let x=s;x<Math.min(width,row.length);x++)a[x]=k;return a});
const canvas=Array.from({length:38},()=>Array(256).fill(0));
const widths=[12,14,14,11,14,14,14,12],tokens=[..."CADENADE"];let x=2;
for(let i=0;i<tokens.length;i++){let a=stretch(G[tokens[i]],widths[i]);for(let y=0;y<38;y++)for(let j=0;j<a[y].length;j++)if(a[y][j])canvas[y][x+j]=a[y][j];x+=a[0].length+(i===5?5:2)}
f.need(x-2<=127,"left cell overflow");
const out=r.slice(),crop=new Uint8Array(256*38*4);
let leftEnd=-1,rightStart=256;for(let y=0;y<38;y++)for(let x=0;x<256;x++){let v=0;if(x<128){v=canvas[y][x];if(!v){let near=false,shadow=false;for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)if(canvas[y+dy]?.[x+dx])near=true;if(canvas[y-2]?.[x-1]||canvas[y-1]?.[x-2])shadow=true;v=near?3:shadow?1:0}}else{v=src[y][x-128]}if(v&&x<128)leftEnd=Math.max(leftEnd,x);if(v&&x>=128)rightStart=Math.min(rightStart,x);let p=(y*256+x)*4;crop.set(pal[v],p);out.set(pal[v],((y+218)*512+x+256)*4)}
for(let y=0;y<38;y++)for(let x=0;x<128;x++){let p=((y+218)*512+x+256)*4,q=p+128*4;f.need(r.slice(p,p+4).every((v,j)=>v===out[q+j]),"COLOR crop mismatch")}
return {out,crop,pal,leftEnd,rightStart,blankColumns:rightStart-leftEnd-1}}

if(typeof module!=="undefined")module.exports={revise3};

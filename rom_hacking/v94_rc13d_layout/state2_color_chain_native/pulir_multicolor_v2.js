function revise(r,f){
const pal=[],lookup=new Map(),src=Array.from({length:38},()=>Array(256).fill(0));
for(let y=0;y<38;y++)for(let x=0;x<256;x++){let p=((y+218)*512+x+256)*4,k=f.u32(r,p);if(!lookup.has(k)){lookup.set(k,pal.length);pal.push([...r.slice(p,p+4)])}src[y][x]=lookup.get(k)}
f.need(pal.length===15&&pal[0][3]===0,"source native palette");
const H=38;
function glyph(x0,x1){let a=src.map(row=>row.slice(x0,x1).map(v=>v>=7?v:0));return trim(a)}
function trim(a){let lo=a[0].length,hi=-1;for(let row of a)for(let i=0;i<row.length;i++)if(row[i]){lo=Math.min(lo,i);hi=Math.max(hi,i)}f.need(hi>=lo,"empty glyph");return a.map(row=>row.slice(lo,hi+1))}
let G={C:glyph(4,25),O:glyph(25,48),L:glyph(49,66),R:glyph(92,114),A:glyph(196,218),N:glyph(231,255)};
function stretch(a,w){return a.map(row=>Array.from({length:w},(_,x)=>row[Math.min(row.length-1,Math.floor((x+.5)*row.length/w))]))}
function ink(y){let hist=new Map();for(let x=0;x<256;x++){let v=src[y][x];if(v>=7)hist.set(v,(hist.get(v)||0)+1)}return [...hist].sort((a,b)=>b[1]-a[1])[0]?.[0]||7}
let O=G.O,L=G.L;
let D=O.map((row,y)=>{let out=row.slice(),active=row.some(Boolean);if(active){let hi=row.findLastIndex(Boolean),lo=row.findIndex(Boolean);let stem=4;if(y>=7&&y<=29){for(let x=0;x<stem;x++)out[x]=ink(y);if(y<=10||y>=27)for(let x=stem;x<=hi;x++)if(x<lo||!out[x])out[x]=ink(y)}else if(y>=4&&y<=32){for(let x=Math.min(lo,2);x<lo;x++)out[x]=ink(y)}}return out});
G.D=trim(D);
let E=Array.from({length:H},(_,y)=>{let row=L[y].slice();let on=row.some(Boolean);if(!on)return row;let k=ink(y),s=row.findIndex(Boolean);if(y>=5&&y<=9){let n=[8,12,14,15,14][y-5];for(let x=s;x<Math.min(n,row.length);x++)row[x]=k}if(y>=15&&y<=19){let n=[10,12,13,12,10][y-15];for(let x=s;x<Math.min(n,row.length);x++)row[x]=k}return row});G.E=trim(E);
// Core only: existing multicolor fill; one dark outline applied to the full phrase.
const canvas=Array.from({length:H},()=>Array(256).fill(0));
function layout(tokens,maxWidth,align){let glyphs=tokens.filter(t=>t!==" "),spaces=tokens.filter(t=>t===" ").length,base= glyphs.reduce((n,t)=>n+G[t][0].length,0);let gap=2,wordgap=5,available=maxWidth-gap*(glyphs.length-1-spaces)-wordgap*spaces;let scale=Math.min(1,available/base),widths=glyphs.map(t=>Math.max(4,Math.floor(G[t][0].length*scale)));let room=available-widths.reduce((a,b)=>a+b,0);for(let i=0;i<widths.length&&room>0;i++,room--)widths[i]++;let total=widths.reduce((a,b)=>a+b,0)+gap*(glyphs.length-1-spaces)+wordgap*spaces;let x=align==="right"?126-total:130,first=x,i=0;
for(let t of tokens){if(t===" "){x+=wordgap-gap;continue}let a=stretch(G[t],widths[i++]);for(let y=0;y<H;y++)for(let j=0;j<a[y].length;j++)if(a[y][j])canvas[y][x+j]=a[y][j];x+=a[0].length+gap}return {first,last:x-gap-1,widths,scale}}
const a=layout([... "CADENA"],122,"right"),b=layout([... "DE COLOR"],122,"left");
const out=r.slice(),crop=new Uint8Array(256*H*4);
for(let y=0;y<H;y++)for(let x=0;x<256;x++){let v=canvas[y][x];if(!v){let near=false,shadow=false;for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){if(canvas[y+dy]?.[x+dx])near=true}if(canvas[y-2]?.[x-1]||canvas[y-1]?.[x-2])shadow=true;v=near?3:shadow?1:0}let p=(y*256+x)*4;crop.set(pal[v],p);out.set(pal[v],((y+218)*512+x+256)*4)}
return {out,crop,pal,a,b,glyphWidths:Object.fromEntries(Object.entries(G).map(([k,a])=>[k,a[0].length]))}}

if(typeof module!=="undefined")module.exports={revise};

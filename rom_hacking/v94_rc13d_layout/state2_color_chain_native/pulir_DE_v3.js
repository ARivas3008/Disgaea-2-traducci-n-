function polishDE(base,prev,f){
const pal=[],lookup=new Map(),src=[];
for(let y=0;y<38;y++){let row=[];for(let x=0;x<256;x++){let p=((y+218)*512+x+256)*4,k=f.u32(base,p);if(!lookup.has(k)){lookup.set(k,pal.length);pal.push([...base.slice(p,p+4)])}row.push(lookup.get(k))}src.push(row)}
f.need(pal.length===15,"native palette");
// Letter silhouettes, row coordinates in the native 38px cell. Use the original L stem's color at each height.
const D=[
[3,10], [1,13], [1,15], [2,16], [2,16], [2,6,10,17], [2,6,12,17], [2,6,13,18], [2,6,13,18], [2,6,14,18], [2,6,14,18], [2,6,14,18], [2,6,14,18], [2,6,14,18], [2,6,14,18], [2,6,14,18], [2,6,14,18], [2,6,14,18], [2,6,13,18], [2,6,13,17], [2,6,12,17], [2,6,11,16], [2,7,9,16], [2,15], [1,15], [1,14], [1,12], [2,10], [3,8]
];
const E=[
[2,11], [1,13], [1,14], [2,14], [2,13], [2,6], [2,6], [2,6], [2,6], [2,6], [2,6], [2,9], [2,11], [2,12], [2,12], [2,11], [2,9], [2,6], [2,6], [2,6], [2,6], [2,6], [2,6], [2,7,11,13], [2,14], [1,14], [1,13], [2,12], [3,10]
];
const canvas=Array.from({length:38},()=>Array(256).fill(0));
function ink(y){let hist=new Map();for(let x=49;x<66;x++){let v=src[y][x];if(v>=7)hist.set(v,(hist.get(v)||0)+1)}if(hist.size===0){for(let x=0;x<256;x++){let v=src[y][x];if(v>=7)hist.set(v,(hist.get(v)||0)+1)}}return [...hist].sort((a,b)=>b[1]-a[1])[0]?.[0]||7}
for(let [start,rows] of [[130,D],[150,E]])for(let i=0;i<rows.length;i++){let y=i+5,k=ink(y),sp=rows[i];for(let j=0;j<sp.length;j+=2)for(let x=sp[j];x<sp[j+1];x++)canvas[y][start+x]=k}
const out=prev.slice();
for(let y=0;y<38;y++)for(let x=128;x<167;x++){let v=canvas[y][x];if(!v){let near=false,shadow=false;for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)if(canvas[y+dy]?.[x+dx])near=true;if(canvas[y-2]?.[x-1]||canvas[y-1]?.[x-2])shadow=true;v=near?3:shadow?1:0}out.set(pal[v],((y+218)*512+x+256)*4)}
return out}

if(typeof module!=="undefined")module.exports={polishDE};

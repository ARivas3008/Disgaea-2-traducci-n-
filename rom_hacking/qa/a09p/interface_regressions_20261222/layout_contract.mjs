// Contratos originales de interfaz independientes del motor. Requieren medida real de avance.
function checkedWidth(measure,text){let n=measure(text);if(!Number.isFinite(n)||n<0)throw Error("Medida de glifo no válida");return n;}

function wrapMeasured(text,width,measure){
  if(!Number.isFinite(width)||width<=0)throw Error("Ancho útil inválido");
  const lines=[];
  for(const paragraph of String(text).split("\n")){
    const words=paragraph.trim().split(/\s+/).filter(Boolean);
    if(!words.length){lines.push("");continue;}
    let line="";
    for(const word of words){
      if(checkedWidth(measure,word)>width)return {status:"word_too_wide",word_length:[...word].length,lines:[]};
      const candidate=line?line+" "+word:word;
      if(checkedWidth(measure,candidate)<=width)line=candidate;
      else{lines.push(line);line=word;}
    }
    if(line)lines.push(line);
  }
  return {status:"ok",lines};
}

function planLabelBox({text,maxWidth,minWidth=0,paddingLeft=8,paddingRight=8,reservedEnd=0,columnGap=0,lineHeight=14,maxLines=2},measure){
  for(const v of [maxWidth,minWidth,paddingLeft,paddingRight,reservedEnd,columnGap,lineHeight,maxLines])if(!Number.isFinite(v)||v<0)throw Error("Geometría inválida");
  if(maxWidth<=0||minWidth>maxWidth||maxLines<1||!Number.isInteger(maxLines)||lineHeight<=0)throw Error("Límites inválidos");
  const margins=paddingLeft+paddingRight+reservedEnd+(reservedEnd?columnGap:0),usable=maxWidth-margins;
  if(usable<=0)return {status:"relayout_required",reason:"no_text_area"};
  const first=String(text).split("\n"),needed=Math.max(0,...first.map(s=>checkedWidth(measure,s)))+margins;
  if(needed<=maxWidth&&first.length<=maxLines)return {status:"ok",width:Math.max(minWidth,Math.ceil(needed)),lines:first,textScale:1,height:first.length*lineHeight,usable:Math.max(minWidth,Math.ceil(needed))-margins};
  const wrapped=wrapMeasured(text,usable,measure);
  if(wrapped.status!=="ok"||wrapped.lines.length>maxLines)return {status:"relayout_required",reason:wrapped.status!=="ok"?wrapped.status:"too_many_lines",requiredWidth:Math.ceil(needed),textScale:1};
  return {status:"ok",width:maxWidth,lines:wrapped.lines,textScale:1,height:wrapped.lines.length*lineHeight,usable};
}

function rectOverlap(a,b){return a.x<b.x+b.w&&a.x+a.w>b.x&&a.y<b.y+b.h&&a.y+a.h>b.y;}

function auditGeometry({panel,labels,protectedRegions=[]}){
  const valid=r=>r&&["x","y","w","h"].every(k=>Number.isFinite(r[k]))&&r.w>=0&&r.h>=0;
  if(!valid(panel)||[...labels,...protectedRegions].some(r=>!valid(r)))throw Error("Rectángulo inválido");
  const out=[];
  for(const a of labels){
    if(a.x<panel.x||a.y<panel.y||a.x+a.w>panel.x+panel.w||a.y+a.h>panel.y+panel.h)out.push({id:a.id,type:"CLIPPING"});
    for(const b of protectedRegions)if(rectOverlap(a,b))out.push({id:a.id,other:b.id,type:"PROTECTED_OVERLAP"});
  }
  for(let i=0;i<labels.length;i++)for(let j=i+1;j<labels.length;j++)if(rectOverlap(labels[i],labels[j]))out.push({id:labels[i].id,other:labels[j].id,type:"LABEL_OVERLAP"});
  return out;
}

function planPages(groups,{width,maxLines=3},measure){
  if(!Number.isInteger(maxLines)||maxLines<1||!Number.isFinite(width)||width<=0)throw Error("Paginación inválida");
  const batches=[];
  const contextFields=["event","speaker","portrait","boxType","voice"];
  for(const g of groups){
    if(typeof g.text!=="string"||!g.id||typeof g.breakBefore!=="string")throw Error("Grupo incompleto");
    const safe=Array.isArray(g.controls)&&g.controls.length===0&&!g.barrier&&!/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/.test(g.text)&&contextFields.every(k=>Object.hasOwn(g,k));
    if(!safe){batches.push({groups:[g],opaque:true});continue;}
    const last=batches.at(-1),p=last?.groups.at(-1);
    if(last&&!last.opaque&&g.breakBefore==="layout"&&contextFields.every(k=>g[k]===p[k])&&(g.voice===null||(g.voiceMergeAllowed===true&&p.voiceMergeAllowed===true)))last.groups.push(g);
    else batches.push({groups:[g],opaque:false});
  }
  return batches.map(b=>{
    const ids=b.groups.map(g=>g.id);
    if(b.opaque)return {status:"manual_review",ids,reason:"control_or_unverified_context"};
    const text=b.groups.map(g=>g.text.trim()).join(" ");
    const w=wrapMeasured(text,width,measure);
    if(w.status!=="ok")return {status:"manual_review",ids,reason:w.status};
    const pages=[];for(let i=0;i<w.lines.length;i+=maxLines)pages.push(w.lines.slice(i,i+maxLines));
    return {status:"ok",ids,pages,mergedLayouts:b.groups.length-1};
  });
}

export {checkedWidth,wrapMeasured,planLabelBox,rectOverlap,auditGeometry,planPages};

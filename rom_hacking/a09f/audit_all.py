#!/usr/bin/env python3
"""Conservative complete ISO inventory + structured textual/geometry checks.
No extracted game content is emitted. Width thresholds are candidates unless
the renderer geometry and ABI have been verified separately."""
import sys,struct,hashlib,json,mmap,re,collections
from pathlib import Path
from audit_regressions import iso_files,db_records,lzs,members
from fit import width
from talkfix import enc
P=Path(__file__).resolve().parent
TOKENS=('HP','SP','HIT','SPD','ATK','LV','COUNTER')
PAT=re.compile(rb'(?<![A-Za-z0-9_])(?:'+b'|'.join(x.encode() for x in TOKENS)+rb')(?![A-Za-z0-9_])')
MARKER=re.compile(rb'~@(\d{4})@~')
def sha(b):return hashlib.sha256(b).hexdigest()
def unpack_nis(b):
 n=struct.unpack_from('<I',b,12)[0];assert 16+44*n<=len(b)
 for i in range(n):
  p=16+44*i;name=b[p:p+32].split(b'\0')[0].decode('ascii');off,size=struct.unpack_from('<II',b,p+32);assert 16+44*n<=off<=off+size<=len(b)
  yield name,b[off:off+size]
def main():
 with open(sys.argv[1],'rb') as f,open(sys.argv[2],'rb') as j,open(sys.argv[3],'rb') as a,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as iso,mmap.mmap(j.fileno(),0,access=mmap.ACCESS_READ) as jp,mmap.mmap(a.fileno(),0,access=mmap.ACCESS_READ) as prev:
  fs=iso_files(iso);js=iso_files(jp);ps=iso_files(prev)
  assert set(fs)==set(js)==set(ps)
  r={'iso_sha256':sha(iso),'bytes':len(iso),'files':[],'archive_members':0,'decoded_lzs':0,'lzs_errors':[],'text_candidates':[],'markers':collections.Counter(),'marker_errors':[],'talk_tables':[],'field_widths':{},'unparsed_fields':[],'texture_shapes':{},'old_tokens_in_verified_fields':[]}
  eb,el=fs['/PSP_GAME/SYSDIR/EBOOT.BIN'];e=iso[eb:eb+el]
  def resolve(s):
   v=MARKER.fullmatch(s)
   if not v:return s
   i=int(v[1]);p=0x18f000+i*112;assert p+112<=len(e)
   t=e[p:p+112].split(b'\0')[0];assert t and len(t)<112,(i,p)
   return t
  def fieldscan(k,b,stride,fields):
   count=struct.unpack_from('<I',b)[0];assert 8+stride*count<=len(b) and len(b)-8-stride*count<=16
   for label,offset,length,budget,classification in fields:
    widths=[];old=[]
    for i in range(count):
     raw=b[8+i*stride+offset:8+i*stride+offset+length].split(b'\0')[0]
     t=resolve(raw)
     if not t:continue
     try:w=width(e,t)
     except (IndexError,ValueError):
      r['unparsed_fields'].append({'resource':k,'field':label,'record':i,'reason':'incomplete or unknown glyph sequence; field layout needs confirmation'});continue
     widths.append((i,w,int(MARKER.fullmatch(raw)[1]) if MARKER.fullmatch(raw) else None))
     for m in PAT.finditer(t):old.append({'record':i,'token':m[0].decode()})
    r['old_tokens_in_verified_fields'] += [{'resource':k,'field':label,**x} for x in old]
    r['field_widths'][k+'/'+label]={'records':count,'nonempty':len(widths),'max_px':max((x[1] for x in widths),default=0),'budget_px':budget,'classification':classification,'over_budget':sum(x[1]>budget for x in widths),'ids_over_budget':[[i,w,bank] for i,w,bank in widths if w>budget]}
  def talk(k,b):
   n,d=struct.unpack_from('<II',b);assert n==d and 0<n<20000
   base=8+n*32;offsets=[struct.unpack_from('<I',b,8+i*32)[0] for i in range(n)]+[len(b)-base]
   assert offsets[0]==0 and all(x<=y for x,y in zip(offsets,offsets[1:]))
   hits=[];runs=0
   for mt in re.finditer(rb'(?:\xf0[\x40-\xff]){2,}',b[base:]):
    runs+=1;vals=mt[0][1::2]
    for t in TOKENS:
     for m in re.finditer(rb'(?<![\x66-\x7f\x81-\x9a])'+re.escape(enc(t)[1::2])+rb'(?![\x66-\x7f\x81-\x9a])',vals):hits.append({'offset':base+mt.start()+m.start()*2,'token':t})
   old=sum(b.count(enc(t)) for t in ['Aprender técnicas espec.','Tabla de bonificaciones'])
   r['talk_tables'].append({'resource':k,'entries':n,'encoded_runs':runs,'obsolete_phrase_matches':old,'token_hits':hits})
  def inspect(k,b):
   name=k.rsplit('/',1)[-1];low=name.lower()
   if low.endswith('.txp'):
    if len(b)>=16:
     w,h,pal=struct.unpack_from('<HHH',b)
     r['texture_shapes'][k]={'width':w,'height':h,'palette_entries':pal,'bytes':len(b)}
    return
   if not low.endswith(('.dat','.bin')) or low.startswith('anm'):return
   if low.startswith('talk') and low.endswith('.dat'):
    talk(k,b);return
   if low in ('script00.dat',) or low.startswith('script'):return
   for m in MARKER.finditer(b):
    r['markers'][k]+=1
    try:resolve(m[0])
    except AssertionError:r['marker_errors'].append({'resource':k,'offset':m.start(),'id':int(m[1])})
   if name=='InProgramTxtDB.dat':
    rows=db_records(b)
    for i,s in enumerate(rows):
     for m in PAT.finditer(s):r['old_tokens_in_verified_fields'].append({'resource':k,'record':i,'token':m[0].decode()})
   elif name=='charhelp.dat':fieldscan(k,b,152,[(f'line{i+1}',50*i,50,330,'original pane; A09F main cap 426') for i in range(3)])
   elif name=='mitem.dat':fieldscan(k,b,120,[('name',0,21,120,'verified 150px storage lists, A09F capped'),('description',21,62,426,'verified 442px help bar, A09F capped')])
   elif name=='magic.dat':fieldscan(k,b,112,[('name',10,23,120,'verified technique list (0x890daf8), A09F capped'),('description',33,55,426,'verified technique help (0x890de84/df0c/dff8), A09F capped')])
   elif name=='HABIT.dat':fieldscan(k,b,64,[('name',0,24,145,'verified name/count columns (0x8910a98/ac8), A09F capped')])
   elif low=='dungeon.dat':fieldscan(k,b,80,[('name',0,21,213,'previous A08U map list cap')])
   elif low=='char.dat':fieldscan(k,b,246 if name=='char.dat' else 258,[('name',0,23,130,'candidate character lists'),('class',23,23,180,'candidate class label')])
   elif name=='judgment.dat':fieldscan(k,b,64,[('description',0,60,426,'candidate court text')])
   # ASCII-majority textual candidates elsewhere; no raw text or false-positive edits.
   body=b[0x18f000:] if low=='eboot.bin' else b
   for m in PAT.finditer(body):
    p=m.start();q=max(body.rfind(b'\0',max(0,p-100),p)+1,p-100,0);z=body.find(b'\0',m.end(),min(len(body),m.end()+120))
    if z<0:continue
    s=body[q:z]
    if len(s)>=3 and sum(32<=x<127 for x in s)>=.70*len(s):r['text_candidates'].append({'resource':k,'offset':p+(0x18f000 if low=='eboot.bin' else 0),'token':m[0].decode()})
  for k,(o,n) in fs.items():
   assert 0<=o<=o+n<=len(iso)
   jo,jn=js[k];po,pn=ps[k];b=iso[o:o+n];h=sha(b);file={'name':k,'bytes':n,'sha256':h,'diff_from_JP':h!=sha(jp[jo:jo+jn]),'diff_from_A09E':h!=sha(prev[po:po+pn])}
   if k.endswith('/SYSDIR/EBOOT.BIN'):inspect(k,b)
   elif k.endswith('.LZS'):
    try:
     d=lzs(b);ms=list(members(d));r['decoded_lzs']+=1;file['members']=len(ms);r['archive_members']+=len(ms)
     for name,v in ms:inspect(k+'/'+name,v)
    except (AssertionError,ValueError,IndexError,struct.error) as ex:
     raise RuntimeError(('known START container',k,repr(ex)))
   elif b.startswith(b'NISPACK\0'):
    ms=list(unpack_nis(b));file['members']=len(ms);r['archive_members']+=len(ms)
    for name,v in ms:
     if name.lower().endswith('.lzs'):
      try:v=lzs(v);r['decoded_lzs']+=1
      except (AssertionError,ValueError,IndexError,struct.error) as ex:r['lzs_errors'].append({'resource':k+'/'+name,'reason':type(ex).__name__});continue
     inspect(k+'/'+name,v)
   elif k.endswith(('/USRDIR/CHAR.DAT','/USRDIR/NAME.DAT','/USRDIR/DUNGEON.DAT')):
    inspect(k,b)
   elif k.endswith('/USRDIR/START_VM2_JP.DAT'):
    ms=list(members(b));r['archive_members']+=len(ms);file['members']=len(ms)
    for name,v in ms:inspect(k+'/'+name,v)
   r['files'].append(file)
   del b
  r['summary']={'top_level_files':len(fs),'archive_members':r['archive_members'],'lzs_decoded':r['decoded_lzs'],'lzs_errors':len(r['lzs_errors']),'textures_inventory':len(r['texture_shapes']),'marker_references':sum(r['markers'].values()),'marker_errors':len(r['marker_errors']),'talk_tables':len(r['talk_tables']),'talk_entries':sum(t['entries'] for t in r['talk_tables']),'old_talk_tokens':sum(len(t['token_hits']) for t in r['talk_tables']),'obsolete_talk_phrases':sum(t['obsolete_phrase_matches'] for t in r['talk_tables']),'unparsed_fields':len(r['unparsed_fields']),'old_verified_field_tokens':len(r['old_tokens_in_verified_fields']),'ascii_candidate_hits':len(r['text_candidates']),'modified_files_vs_A09E':[x['name'] for x in r['files'] if x['diff_from_A09E']]}
  r['unclassified_wide_bank_markers']=[]
  for i in range(1077,1665):
   t=e[0x18f000+i*112:0x18f000+(i+1)*112].split(b'\0')[0]
   w=width(e,t)
   if w>426:r['unclassified_wide_bank_markers'].append({'id':i,'width_px':w,'status':'visual/caller budget not established'})
  (P/'audit_all.json').write_text(json.dumps(r,indent=2))
  print(json.dumps(r['summary'],indent=2))
  for k,v in r['field_widths'].items():print(k,v['nonempty'],v['over_budget'],v['max_px'])
  print('TEXT CANDIDATES',r['text_candidates'][:20]);print('MARKER ERRORS',r['marker_errors'][:15])
if __name__=='__main__':main()

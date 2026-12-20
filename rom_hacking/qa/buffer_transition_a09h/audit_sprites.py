#!/usr/bin/env python3
"""Read-only audit of RGBA palette and indexed planes. No game assets exported."""
import sys,struct,hashlib,json,mmap,collections
from pathlib import Path
import numpy as np
def dec(s):
 size,packed=struct.unpack_from('<II',s,4);assert packed==len(s)-4
 m=s[12];o=bytearray();i=16
 while i<len(s):
  x=s[i];i+=1
  if x!=m:o.append(x);continue
  dd=s[i];i+=1
  if dd==m:o.append(m);continue
  n=s[i];i+=1
  if dd>m:dd-=1
  assert 0<dd<=len(o) and n>0
  o.extend((o[-dd:]*((n+dd-1)//dd))[:n])
 assert len(o)==size;return bytes(o)
def start(s):
 n=struct.unpack_from('<I',s)[0];h=16+32*n;p=h
 for i in range(n):
  t=16+32*i;end=h+struct.unpack_from('<I',s,t)[0];name=s[t+4:t+32].split(b'\0')[0].decode('ascii');assert p<=end<=len(s);yield name,s[p:end];p=end
 assert p==len(s)
def nis(s):
 n=struct.unpack_from('<I',s,12)[0];assert 16+44*n<=len(s)
 for i in range(n):
  t=16+44*i;name=s[t:t+32].split(b'\0')[0].decode('ascii');off,size=struct.unpack_from('<II',s,t+32);assert off+size<=len(s);yield name,s[off:off+size]

def unsw(raw,w,h,nb):
 b=np.frombuffer(raw,np.uint8).reshape(h//8,w*nb//8//16,8,16).transpose(0,2,1,3).reshape(h,w*nb//8)
 if nb==8:return b.copy()
 a=np.empty((h,w),np.uint8);a[:,::2]=b&15;a[:,1::2]=b>>4;return a

U=lambda b,o:struct.unpack_from('<I',b,o)[0]
H=lambda b:hashlib.sha256(b).hexdigest()
def resources(path,idx):
 txp={};anm={}
 with open(path,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as iso:
  def take(k,b):
   low=k.lower()
   if low.endswith('.txp'):txp[k]=b
   elif '/anm' in low and low.endswith(('.dat','.lzs')):
    anm[k]=dec(b) if low.endswith('.lzs') else b
  for k,z in idx['files'].items():
   o,n=z['offset'],z['bytes'];b=iso[o:o+n]
   if k.endswith('.TXP'):take(k,b)
   elif k.endswith('.LZS') or k.endswith('/START_VM2_JP.DAT'):
    for name,r in start(dec(b) if k.endswith('.LZS') else b):take(k+'/'+name,r)
   elif b.startswith(b'NISPACK\0'):
    for name,r in nis(b):take(k+'/'+name,r)
 return txp,anm
def unpack_indices(x,nb):
 a=np.frombuffer(x,np.uint8)
 if nb==8:return a
 b=np.empty(len(a)*2,np.uint8);b[::2]=a&15;b[1::2]=a>>4;return b
def pal_metrics(p,q):
 a=np.frombuffer(p,np.uint8).reshape(-1,4);b=np.frombuffer(q,np.uint8).reshape(-1,4)
 return {'changed_entries':int(np.count_nonzero(np.any(a!=b,axis=1))),'alpha_changes':int(np.count_nonzero(a[:,3]!=b[:,3])),'transparent_to_visible':np.flatnonzero((a[:,3]==0)&(b[:,3]>0)).tolist(),'visible_to_transparent':np.flatnonzero((a[:,3]>0)&(b[:,3]==0)).tolist(),'zero_entry_JP':a[0].tolist(),'zero_entry_A09H':b[0].tolist()}
def txp_planes(b):
 w,h,n=struct.unpack_from('<HHH',b)
 nb=4 if n==16 else 8 if n==256 else 0
 if not nb or not w or not h:raise ValueError('unsupported TXP header')
 sz=w*h*nb//8;pal=b[16:len(b)-sz];raw=b[-sz:]
 if not len(pal) or len(pal)%(n*4):raise ValueError(f'unclassified palette layout bytes={len(pal)},entries={n}')
 return (w,h,nb),[pal[i:i+n*4] for i in range(0,len(pal),n*4)],raw
def blocks(b):
 n=U(b,0);p=16;res=[]
 for i in range(n):
  size=U(b,p)
  if size<56 or p+size>len(b):raise ValueError(f'block {i} bounds')
  o=struct.unpack_from('<9I',b,p+24)
  if not all(4<=x<=size for x in o) or sorted(o)!=list(o):raise ValueError(f'block {i} offsets {o}')
  ts=list(struct.iter_unpack('<IHHBBBB',b[p+o[4]:p+o[5]]))
  ps=list(struct.iter_unpack('<II',b[p+o[3]:p+o[4]]))
  rs=list(struct.iter_unpack('<8H',b[p+o[5]:p+o[6]]))
  pp=[];planes=[]
  for off,nc in ps:
   if nc<16 or nc%16!=0 or off<0 or off+nc*4>size:raise ValueError(f'block {i} palette {off}/{nc}')
   pp.append(b[p+off:p+off+4*nc])
  for off,w,h,nb,*flags in ts:
   if nb not in (4,8) or not w or not h or off+w*h*nb//8>size:raise ValueError(f'block {i} plane {(off,w,h,nb)}')
   planes.append(b[p+off:p+off+w*h*nb//8])
  res.append({'size':size,'pos':p,'offs':o,'textures':ts,'pals':ps,'rects':rs,'data':planes,'paldata':pp})
  p+=size
 if p!=len(b):raise ValueError(f'container trail {len(b)-p}')
 return res
def index_metrics(raw1,raw2,p1,p2,nb,mask=None):
 a=unpack_indices(raw1,nb);b=unpack_indices(raw2,nb)
 if len(a)!=len(b):return None
 if len(p1)!=4*(1<<nb) or len(p2)!=len(p1):return None
 pa=np.frombuffer(p1,np.uint8).reshape(-1,4);pb=np.frombuffer(p2,np.uint8).reshape(-1,4)
 trans=(pa[a,3]==0)&(pb[b,3]>0)
 white=np.all(pb[b,:3]>=235,axis=1)&(pb[b,3]>0)
 return {'index_changes':int(np.count_nonzero(a!=b)),'new_visible_from_transparent':int(np.count_nonzero(trans)),'new_white_from_transparent':int(np.count_nonzero(trans&white))}
def run(idx,jp,a09h):
 jt,ja=resources(jp,idx['JP']);at,aa=resources(a09h,idx['A09H'])
 r={'txp_inventory':len(jt),'anm_inventory':len(ja),'same_name_sets':set(jt)==set(at) and set(ja)==set(aa),'txp_changed':[],'txp_unclassified':[],'anm_changed':[],'anm_unclassified':[],'anm_parsed_members':0,'anm_parsed_blocks':0,'anm_parsed_planes':0,'anm_parsed_palettes':0}
 for k,j in jt.items():
  a=at[k]
  try:d,p,q=txp_planes(j);dd,pp,qq=txp_planes(a);assert d==dd and len(p)==len(pp)
  except Exception as ex:r['txp_unclassified'].append({'name':k,'changed':j!=a,'reason':repr(ex)});continue
  if j==a:continue
  bm=[]
  for i,(x,y) in enumerate(zip(p,pp)):bm.append({'bank':i,**pal_metrics(x,y),**index_metrics(q,qq,x,y,d[2])})
  r['txp_changed'].append({'name':k,'dimensions':d,'banks':bm})
 for k,j in ja.items():
  a=aa[k]
  try:jb=blocks(j);ab=blocks(a);assert len(jb)==len(ab)
  except Exception as ex:r['anm_unclassified'].append({'name':k,'changed':j!=a,'reason':repr(ex)});continue
  r['anm_parsed_members']+=1;r['anm_parsed_blocks']+=len(jb);r['anm_parsed_planes']+=sum(len(x['data']) for x in jb);r['anm_parsed_palettes']+=sum(len(x['paldata']) for x in jb)
  if j==a:continue
  ch=[]
  for i,(x,y) in enumerate(zip(jb,ab)):
   pal=[]
   for pi,(p,pp) in enumerate(zip(x['paldata'],y['paldata'])):
    if p==pp:continue
    z=pal_metrics(p,pp) if len(p)==len(pp) else {'size_changed':True}
    pal.append({'bank':pi,**z})
   ts=[]
   for ti,(q,qq) in enumerate(zip(x['data'],y['data'])):
    if q==qq:continue
    p1=x['paldata'];p2=y['paldata'];nb=x['textures'][ti][3]
    bank_metrics=[]
    for pi,(p,pp) in enumerate(zip(p1,p2)):
     im=index_metrics(q,qq,p,pp,nb)
     if im:bank_metrics.append({'bank':pi,**im})
    # Rectangle 0 often is empty; some rects reference shared external planes.
    # Only look at in-range rects with documented x,y,w,h layout.
    w,h=x['textures'][ti][1:3]
    rect=[(u[4],u[5],u[6],u[7]) for u in x['rects'] if u[0]==ti and u[6] and u[7] and u[4]+u[6]<=w and u[5]+u[7]<=h]
    outside=None;new_white_outside=[]
    if rect and x['textures'][ti][1:4]==y['textures'][ti][1:4] and len(q)==len(qq) and len(q)==w*h*nb//8 and h%8==0 and w*nb//8%16==0:
     # Flag 1 means tiled data in observed assets; compare spatially only for that known flag.
     if x['textures'][ti][-1]==1:
      u=unsw(q,w,h,nb);v=unsw(qq,w,h,nb)
     else:
      u=unpack_indices(q,nb).reshape(h,w);v=unpack_indices(qq,nb).reshape(h,w)
     covered=np.zeros((h,w),bool)
     for xx,yy,ww,hh in rect:covered[yy:yy+hh,xx:xx+ww]=True
     outside=int(np.count_nonzero((u!=v)&~covered))
     for pi,(p,pp) in enumerate(zip(p1,p2)):
      if len(p)!=4*(1<<nb) or len(pp)!=len(p):continue
      pc=np.frombuffer(p,np.uint8).reshape(-1,4);pd=np.frombuffer(pp,np.uint8).reshape(-1,4)
      m=(pc[u,3]==0)&(pd[v,3]>0)&np.all(pd[v,:3]>=235,axis=2)&~covered
      if m.any():new_white_outside.append({'bank':pi,'pixels':int(m.sum())})
    ts.append({'plane':ti,'dimensions':x['textures'][ti][1:4],'bank_metrics':bank_metrics,'changed_indices_outside_valid_rects':outside,'new_white_outside_valid_rects':new_white_outside})
   if pal or ts or x['rects']!=y['rects'] or x['textures']!=y['textures'] or x['pals']!=y['pals'] or x['size']!=y['size']:
    ch.append({'block':i,'size':[x['size'],y['size']],'textures_counts':[len(x['textures']),len(y['textures'])],'palette_counts':[len(x['pals']),len(y['pals'])],'rect_count':[len(x['rects']),len(y['rects'])],'rects_equal':x['rects']==y['rects'],'texture_descriptors_equal':x['textures']==y['textures'],'palette_descriptors_equal':x['pals']==y['pals'],'changed_palettes':pal,'changed_planes':ts})
  r['anm_changed'].append({'name':k,'blocks':ch})
 return r
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('inventory',type=Path);ap.add_argument('original',type=Path);ap.add_argument('patched',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args()
 idx=json.load(open(args.inventory))
 r=run(idx,args.original,args.patched)
 args.output.write_text(json.dumps(r,indent=2))
 print({k:v for k,v in r.items() if not isinstance(v,list)})
 print('TXP changed',len(r['txp_changed']),'unclassified',r['txp_unclassified'])
 print('ANM changed',len(r['anm_changed']),'unclassified',len(r['anm_unclassified']), 'changed unclassified', [x for x in r['anm_unclassified'] if x['changed']])
 for x in r['txp_changed']:
  y=[b for b in x['banks'] if b['alpha_changes']]
  if y:print('TXP alpha',x['name'],[(b['bank'],b['alpha_changes'],b['transparent_to_visible'],b['zero_entry_JP'],b['zero_entry_A09H']) for b in y])
 for x in r['anm_changed']:
  for b in x['blocks']:
   y=[p for p in b['changed_palettes'] if p.get('alpha_changes',0)]
   if y:print('ANM alpha',x['name'],b['block'],[(p['bank'],p['alpha_changes'],p['transparent_to_visible']) for p in y])
   if not b['rects_equal'] or b['size'][0]!=b['size'][1] or b['textures_counts'][0]!=b['textures_counts'][1]:print('STRUCT',x['name'],b['block'], b['size'],b['rects_equal'],b['textures_counts'])
   w=[(p['plane'],p['new_white_outside_valid_rects']) for p in b['changed_planes'] if p['new_white_outside_valid_rects']]
   if w: print('WHITE OUTSIDE',x['name'],b['block'],w)

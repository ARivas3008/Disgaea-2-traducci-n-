from scan_plates import *
import collections
def amap(m,path):
 o,z=tree(m)[path];pack=m[o:o+z]
 return {n:(a,b) for n,a,b in pack_members(pack)},pack
def decoded(p,rec,n):
 a,z=rec;v=p[a:a+z];return dec(v) if n.endswith('.lzs') else v
def textures(b):
 for i,p,s,h,tex,pal,uv in blocks(b):
  for ti,(a,w,hh,nb,_,_,flag) in enumerate(tex):
   if nb not in (4,8) or not w or not hh or a+w*hh*nb//8>s:continue
   raw=b[p+a:p+a+w*hh*nb//8]; desc=[t for t in uv if t[0]==ti]
   yield (i,ti,h[0]),(w,hh,nb,flag,raw,p,pal,desc)
def rgba(b,t):
 w,h,nb,flag,raw,p,pal,desc=t
 if flag:
  if w*nb//8%16 or h%8:return
  q=unsw(raw,w,h,nb)
 elif nb==8:q=np.frombuffer(raw,np.uint8).reshape(h,w)
 else:
  a=np.frombuffer(raw,np.uint8);q=np.empty(w*h,np.uint8);q[::2]=a&15;q[1::2]=a>>4;q=q.reshape(h,w)
 # UV rect palette index r[1]; choose first; multiple banks recorded for review.
 # verify against prior news atlas palette 1.
 pi=desc[0][1] if desc else 0
 if pi>=len(pal):pi=0
 if not pal:return
 po=p+pal[pi][0]
 colors=np.frombuffer(b[po:po+(1<<nb)*4],np.uint8)
 if len(colors)!=(1<<nb)*4:return
 return colors.reshape(-1,4)[q]
def main():
 paths=['../JP.iso','A09O.iso','US.iso']
 with open(paths[0],'rb') as f0,open(paths[1],'rb') as f1,open(paths[2],'rb') as f2,mmap.mmap(f0.fileno(),0,access=mmap.ACCESS_READ) as j,mmap.mmap(f1.fileno(),0,access=mmap.ACCESS_READ) as a,mmap.mmap(f2.fileno(),0,access=mmap.ACCESS_READ) as u:
  rep=[];ims=[];stats=collections.Counter()
  for packname in ['ANMPACK.DAT','SHORTANIMEPACK.DAT','CUTINPACK.DAT']:
   pp='/PSP_GAME/USRDIR/'+packname
   jd,jp=amap(j,pp);ad,ap=amap(a,pp);ud,up=amap(u,pp)
   print(packname,len(jd),len(ad),len(ud),'common',len(set(jd)&set(ud)&set(ad)),flush=True)
   for n in jd:
    if n not in ad or n not in ud:continue
    bj,ba,bu=[decoded(p,d[n],n) for p,d in [(jp,jd),(ap,ad),(up,ud)]]
    if bj==bu and bj==ba:continue
    tj,ta,tu=[dict(textures(b)) for b in (bj,ba,bu)]
    for k,t in tj.items():
     if k not in ta or k not in tu:stats['unmatched']+=1;continue
     v=tu[k];q=ta[k]
     if t[:4]!=v[:4] or t[:4]!=q[:4]:stats['different geometry']+=1;continue
     stats['matched']+=1
     if t[4]==v[4]:stats['same JP/US pixels']+=1;continue
     stats['different JP/US pixels']+=1
     if t[4]==q[4]:stats['unchanged in A09O']+=1
     r0,r1,r2=[rgba(b,x) for b,x in [(bj,t),(ba,q),(bu,v)]]
     if any(x is None for x in (r0,r1,r2)):stats['unparsed']+=1;continue
     # visible pixel change for matching dimensions, alpha >0
     diff=(np.max(np.abs(r0.astype(int)-r2.astype(int)),axis=2)>15)&((r0[:,:,3]>0)|(r2[:,:,3]>0))
     if not diff.any():stats['palette reorder only']+=1;continue
     yy,xx=np.nonzero(diff);box=[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)]
     row=dict(pack=packname,member=n,block=k[0],texture=k[1],native_id=k[2],size=t[:4],changed=int(diff.sum()),rect=box,a09o_same_as_jp=(t[4]==q[4]),uv=t[-1])
     rep.append(row)
     ims.append((r0,r1,r2))
  print('STATS',stats,'candidates',len(rep),flush=True)
  P('diff_anm.json').write_text(json.dumps({'stats':dict(stats),'candidates':rep},indent=2))
  # contact sheets of exact differences, with JP/current/US thumbnails. Avoid giant pages.
  for k in range(0,len(rep),12):
   page=Image.new('RGB',(900,12*110),(50,50,50));dr=ImageDraw.Draw(page)
   for i,(row,trio) in enumerate(zip(rep[k:k+12],ims[k:k+12])):
    dr.text((2,110*i),f'{k+i} {row["member"]} b{row["block"]} t{row["texture"]} id{row["native_id"]}  {row["changed"]} px JP=local {row["a09o_same_as_jp"]}',fill='white')
    for v,arr in enumerate(trio):
     im=Image.fromarray(arr,'RGBA');im.thumbnail((295,90));page.paste(im,(v*300,110*i+18),im)
   page.save(f'diff_{k//12:02d}.png')
if __name__=='__main__':main()

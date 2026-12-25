"""Independent structure verification for A09AG→A09AH."""
from reflow_ag import *
class Raw(Virtual):
 def __init__(self,s):self.s=s
 def read(self,a,n):return self.s[a:a+n]
def main():
 with open('JP.iso','rb') as f,open(next(Path('..').glob('library-read-*/*.xdelta')),'rb') as g,open(next(Path('.').glob('*AH*.xdelta')),'rb') as h,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as n:
  j=Raw(s);v=Virtual(d,s);w=Virtual(n,s);t=v.tree();assert w.tree()==t;tj=j.tree()
  changed=[];identical=[]
  for name,(a,k) in t.items():
   (identical if v.read(a,k)==w.read(a,k) else changed).append(name)
  assert set(changed)=={'/PSP_GAME/USRDIR/START_JP.LZS','/PSP_GAME/USRDIR/SCRIPTPACK.DAT','/PSP_GAME/USRDIR/ANMPACK.DAT'}
  old=dict(start(dec(v.read(*t[changed[changed.index('/PSP_GAME/USRDIR/START_JP.LZS')]]))));new=dict(start(dec(w.read(*t['/PSP_GAME/USRDIR/START_JP.LZS']))))
  assert [k for k in old if old[k]!=new[k]]==['InProgramTxtDB.dat']
  def table(x,path):return dict(nis(x.read(*x.tree()[path])))
  sp='/PSP_GAME/USRDIR/SCRIPTPACK.DAT';ap='/PSP_GAME/USRDIR/ANMPACK.DAT';sh='/PSP_GAME/USRDIR/SHORTANIMEPACK.DAT'
  oldsc,newsc=table(v,sp),table(w,sp);assert [k for k in oldsc if oldsc[k]!=newsc[k]]==['talk06_jp.dat']
  oldan,newan=table(v,ap),table(w,ap);assert [k for k in oldan if oldan[k]!=newan[k]]==['anm9003.lzs']
  zombie={}
  for path in [ap,sh]:
   a,b,c=table(j,path),table(v,path),table(w,path)
   for k in [k for k in a if k in ('anm2031.lzs','anm2032.lzs')]:
    assert a[k]==b[k]==c[k]
    zombie[path+'/'+k]={'sha256':hashlib.sha256(a[k]).hexdigest(),'bytes':len(a[k]),'jp_ag_ah_identical':True}
  charkeys={}
  for label,b,c,rec in [('CHAR.DAT',v.read(*t['/PSP_GAME/USRDIR/CHAR.DAT']),j.read(*tj['/PSP_GAME/USRDIR/CHAR.DAT']),258),('START/char.dat',old['char.dat'],dict(start(dec(j.read(*tj['/PSP_GAME/USRDIR/START_JP.LZS']))))['char.dat'],246)]:
   hits=[]
   for m in re.finditer(b'Zombi',b):
    o=8+(m.start()-8)//rec*rec
    assert b[o+48:o+rec]==c[o+48:o+rec]
    hits.append((o-8)//rec)
   charkeys[label]={'zombie_records':hits,'bytes_48_to_end_match_jp':True}
  qa={'changed_iso_entries':changed,'unchanged_iso_entries_count':len(identical),'start_only_member':'InProgramTxtDB.dat','script_only_member':'talk06_jp.dat','anm_only_member':'anm9003.lzs','zombie_animations':zombie,'zombie_class_data':charkeys,'runtime_certified':False}
  Path('A09AH_VERIFICATION.json').write_text(json.dumps(qa,indent=2)+'\n');print(json.dumps(qa,indent=2))
if __name__=='__main__':main()

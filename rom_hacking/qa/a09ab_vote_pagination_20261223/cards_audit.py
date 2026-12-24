from reflow import *
import unicodedata
def jap_card(b):
 candidates=[]
 for m in re.finditer(b'2',b):
  i=m.start()
  if i+2>=len(b):continue
  n=b[i+1]
  if not 7<=n<=120 or i+2+n>len(b):continue
  x=b[i+2:i+2+n]
  if x[-1]!=0 or 0 in x[:-1]:continue
  try:t=x[:-1].decode('cp932')
  except:continue
  if sum(ord(c)>=0x3000 and (ord(c)<=0x9fff or 0xff00<=ord(c)<=0xffef) for c in t)>=4 and all(ord(c)>=32 for c in t):
   candidates.append((i,len(t),t))
 return candidates
def main():
 with open(P/'JP.iso','rb') as f,open(next(R.glob('library-read-*/*A09AA*.xdelta')),'rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as s,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as d:
  v=Virtual(d,s);t=v.tree();read=lambda p:v.read(*t[p]);st=dict(start(dec(read('/PSP_GAME/USRDIR/START_JP.LZS'))));print('ISO',len(jap_card(st['script00.dat'])),jap_card(st['script00.dat'])[:25],flush=True)
 A=zipfile.ZipFile(next((R/'inputs').glob('*A09M*.zip')));X=zipfile.ZipFile('/mnt/data/Disgaea2_A09AB_DLC_ES_ACUMULATIVOS_DESDE_A09M.zip');man=json.loads(X.read('MANIFIESTO.json'));seen=set()
 for ent in man['entries']:
  key=ent['target_sha256']
  if key in seen:continue
  seen.add(key);a=A.read(ent['file']);d=X.read(ent['patch']);b=apply(a,d);assert sha(b)==key;m=dict(start(dec(dict(nis(b))['start_jp.lzs'])));cs=jap_card(m['script00.dat']);print(ent['file'],len(cs),cs[:25],flush=True)
if __name__=='__main__':main()

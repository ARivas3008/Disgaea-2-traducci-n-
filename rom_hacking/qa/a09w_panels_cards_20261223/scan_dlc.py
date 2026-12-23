from probe import *
from hashlib import sha256
from glob import glob
import json
A=zipfile.ZipFile(glob('../inputs/*/*A09M*.zip')[0]);T=zipfile.ZipFile(glob('../inputs/*A09T*.zip')[0]);M=json.loads(T.read('MANIFIESTO.json'))
def apply(a,d):return b''.join(d[db:db+n] if sb is None else a[sb:sb+n] for _,n,db,sb in spans(d))
def get(name):
 m=next(x for x in M['entries'] if x['file']==name);a=A.read(name);d=T.read(m['patch']);assert sha256(a).hexdigest()==m['source_sha256'];b=apply(a,d);assert sha256(b).hexdigest()==m['target_sha256'];return b

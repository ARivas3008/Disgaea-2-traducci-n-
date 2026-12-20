#!/usr/bin/env python3
"""Read-only structural and playback audit of two user-supplied ISO files."""
import collections, concurrent.futures, hashlib, io, json, mmap, os, struct, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image
def lzs(data):
    size,packed=struct.unpack_from("<II",data,4)
    assert packed==len(data)-4
    mark=data[12];i=16;out=bytearray()
    while i<len(data):
        a=data[i];i+=1
        if a!=mark:out.append(a);continue
        b=data[i];i+=1
        if b==mark:out.append(mark);continue
        n=data[i];i+=1;b-=b>mark
        assert 0<b<=len(out) and n>0
        out.extend((out[-b:]*((n+b-1)//b))[:n])
    assert len(out)==size
    return bytes(out)

def members(data):
    n=U(data,0);p=header=16+32*n
    for i in range(n):
        o=16+32*i;end=header+U(data,o)
        name=data[o+4:o+32].split(b"\0")[0].decode("ascii")
        assert p<=end<=len(data)
        yield name,data[p:end];p=end
    assert p==len(data)

U=lambda d,o:struct.unpack_from('<I',d,o)[0]
B=lambda d,o:struct.unpack_from('>I',d,o)[0]
def sha(d):return hashlib.sha256(d).hexdigest()
def inventory(iso):
    assert iso[32769:32774]==b'CD001'
    errors=[]; dirs=[];files={}
    def readrec(p):
        n=iso[p];r=iso[p:p+n]
        if n<34:raise ValueError(('directory record',p,n))
        x,y=U(r,2),U(r,10)
        if x!=B(r,6) or y!=B(r,14):errors.append(('endian',p))
        return x*2048,y,r[25],r[33:33+r[32]].decode('ascii')
    def walk(o,n,parent):
        dirs.append((o,n,parent));p=o
        assert o+n<=len(iso)
        while p<o+n:
            if not iso[p]:p=(p//2048+1)*2048;continue
            x,y,flags,name=readrec(p);p+=iso[p]
            if name in ('\x00','\x01'):continue
            k=parent+'/'+name.split(';')[0]
            if flags&2:walk(x,y,k)
            else:
                if k in files:errors.append(('duplicate',k))
                files[k]=(x,y)
    x,y,_,_=readrec(16*2048+156);walk(x,y,'')
    v=iso[16*2048:17*2048];vsectors=U(v,80)
    if B(v,84)!=vsectors or vsectors*2048!=len(iso):errors.append(('volume_size',vsectors,len(iso)//2048))
    spans=sorted([(o,o+n,k) for k,(o,n) in files.items()]+[(o,o+n,k+' [DIR]') for o,n,k in dirs])
    for o,z,k in spans:
        if o<0 or z>len(iso) or o%2048:errors.append(('extent',k,o,z))
    for (a,b,k),(c,d,h) in zip(spans,spans[1:]):
        if c<b:errors.append(('overlap',k,h,b-c))
    return files,errors
def audit(path):
    out={'iso':path.name,'files':{},'containers':{},'errors':[],'image_count':0,'pmf':{},'archive_members':0,'lzs_ok':0}
    with open(path,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as d:
        out['sha256']=sha(d)
        fs,errs=inventory(d);out['errors']+=errs
        def check_nis(k,b):
            n=U(b,12);header=16+44*n;assert header<=len(b)
            ranges=[];names=[]
            for i in range(n):
                h=16+44*i;name=b[h:h+32].split(b'\0')[0].decode('ascii');o,s=struct.unpack_from('<II',b,h+32)
                assert header<=o<=o+s<=len(b),(name,o,s,len(b))
                names.append(name);ranges.append((o,o+s,name))
                if name.lower().endswith('.lzs'):
                    try:lzs(b[o:o+s]);out['lzs_ok']+=1
                    except Exception as ex:out['errors'].append((k+'/'+name,'LZS',repr(ex)))
            ranges.sort()
            overlaps=[(a[2],z[2]) for a,z in zip(ranges,ranges[1:]) if a[1]>z[0] and a[:2]!=z[:2]]
            if overlaps:out['errors'].append((k,'member_overlaps',overlaps))
            duplicates=[n for n,c in collections.Counter(names).items() if c>1]
            if duplicates:out['errors'].append((k,'duplicate_names',duplicates))
            return names
        for k,(o,s) in fs.items():
            b=d[o:o+s];out['files'][k]={'offset':o,'bytes':s,'sha256':sha(b)}
            try:
                if k.endswith('.LZS'):
                    m=list(members(lzs(b)));names=[x[0] for x in m];out['lzs_ok']+=1;out['containers'][k]=names;out['archive_members']+=len(names)
                elif k.endswith('/START_VM2_JP.DAT'):
                    names=[x[0] for x in members(b)];out['containers'][k]=names;out['archive_members']+=len(names)
                elif b.startswith(b'NISPACK\0'):
                    names=check_nis(k,b);out['containers'][k]=names;out['archive_members']+=len(names)
                elif k.endswith('.PNG'):
                    with Image.open(io.BytesIO(b)) as im: im.verify()
                    out['image_count']+=1
                elif k.endswith('.PMF'):
                    assert b[:4]==b'PSMF'
                    head,body=struct.unpack_from('>II',b,8)
                    assert head+body==len(b)
                    sectors=body//2048
                    assert body%2048==0
                    packs=sum(b[i:i+4]==b'\x00\x00\x01\xba' for i in range(head,len(b),2048))
                    if packs!=sectors:out['errors'].append((k,'pack_count',packs,sectors))
                    out['pmf'][k]={'header_sha':sha(b[:head]),'sectors':sectors,'pack_headers':packs}
            except Exception as ex:out['errors'].append((k,'parse_error',repr(ex)))
        return out
def video(path,k,info):
    with open(path,'rb') as f:
        f.seek(info['offset']);data=f.read(info['bytes'])
    with tempfile.NamedTemporaryFile(suffix='.pmf') as t:
        t.write(data);t.flush()
        v=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_packets','-show_entries','packet=pts,dts,duration,flags','-of','json',t.name],capture_output=True,text=True)
        p=json.loads(v.stdout)['packets']
        dec=subprocess.run(['ffmpeg','-hide_banner','-v','warning','-threads','2','-i',t.name,'-map','0:v:0','-an','-f','null','-'],capture_output=True,text=True)
        return {'file':k,'packets':len(p),'keyframes':sum('K' in i.get('flags','') for i in p),'pts_duration_sha256':sha(json.dumps([(i.get('pts'),i.get('duration')) for i in p]).encode()),'decode_returncode':dec.returncode,'decode_warnings':dec.stderr.splitlines()}
def get_pack(path,idx):
 with open(path,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as d:
  z=idx['files']['/PSP_GAME/USRDIR/SCRIPTPACK.DAT'];b=d[z['offset']:z['offset']+z['bytes']]
  pack={}
  for i in range(U(b,12)):
   p=16+44*i;name=b[p:p+32].split(b'\0')[0].decode();o,s=struct.unpack_from('<II',b,p+32);pack[name]=b[o:o+s]
  z=idx['files']['/PSP_GAME/USRDIR/START_JP.LZS'];pack.update(dict(members(lzs(d[z['offset']:z['offset']+z['bytes']]))))
  return pack
def verify(b,is_talk):
 n=U(b,0);start=8+32*n if is_talk else 4+4*n;stride=32 if is_talk else 4;head=8 if is_talk else 4
 if is_talk:assert U(b,4)==n
 assert 0<n<20000 and start<=len(b)
 off=[U(b,head+stride*i) for i in range(n)]
 assert off[0]==0 and all(i<=j for i,j in zip(off,off[1:])) and all(0<=i<=len(b)-start for i in off)
 return n,off, b''.join(b[head+stride*i+4: head+stride*(i+1)] for i in range(n)) if is_talk else b[4:start]

def tex(path,idx):
 a={}
 with open(path,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as d:
  def add(k,b):
   w,h,pl=struct.unpack_from('<HHH',b)
   a[k]={'bytes':len(b),'width':w,'height':h,'palette_field':pl,'header_sha256':hashlib.sha256(b[:16]).hexdigest(),'sha256':hashlib.sha256(b).hexdigest()}
  for k,z in idx['files'].items():
   s,n=z['offset'],z['bytes'];b=d[s:s+n]
   if k.endswith('.TXP'):add(k,b)
   elif b.startswith(b'NISPACK\0'):
    for i in range(struct.unpack_from('<I',b,12)[0]):
     o=16+44*i;nm=b[o:o+32].split(b'\0')[0].decode();p,n=struct.unpack_from('<II',b,o+32)
     if nm.lower().endswith('.txp'):add(k+'/'+nm,b[p:p+n])
   elif k.endswith('.LZS'):
    for nm,v in members(lzs(b)):
     if nm.lower().endswith('.txp'):add(k+'/'+nm,v)
 return a

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('original',type=Path);ap.add_argument('patched',type=Path);ap.add_argument('output',type=Path);ap.add_argument('--skip-decode',action='store_true',help='Skip FFmpeg probe/decoding; structural checks still run.');args=ap.parse_args()
    jp,a=args.original,args.patched
    out={}
    for label,path in [('JP',jp),('A09H',a)]:
        out[label]=audit(path)
        s=out[label];print(label,'files',len(s['files']),'members',s['archive_members'],'LZS',s['lzs_ok'],'PNG',s['image_count'],'structural errors',s['errors'],flush=True)
    out['comparison']={'file_names_equal':set(out['JP']['files'])==set(out['A09H']['files']),'member_names_equal':out['JP']['containers']==out['A09H']['containers'],'changed_files':[k for k in out['A09H']['files'] if out['A09H']['files'][k]['sha256']!=out['JP']['files'][k]['sha256']]}
    print('COMPARISON',out['comparison'],flush=True)
    if not args.skip_decode:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as e:
            pending={e.submit(video,path,k,out[label]['files'][k]):(label,k) for label,path in [('JP',jp),('A09H',a)] for k in out[label]['pmf']}
            for f in concurrent.futures.as_completed(pending):
                label,k=pending[f]
                try:out[label]['pmf'][k].update(f.result());print(label,k,f.result()['packets'],f.result()['decode_returncode'],len(f.result()['decode_warnings']),flush=True)
                except Exception as ex:out[label]['errors'].append((k,'video_probe',repr(ex)))
    if not args.skip_decode:
      for k in out['JP']['pmf']:
        j=out['JP']['pmf'][k];a_=out['A09H']['pmf'][k]
        print(k,'same PTS/duration',j.get('pts_duration_sha256')==a_.get('pts_duration_sha256'),'JP/A09H keyframes',j.get('keyframes'),a_.get('keyframes'),flush=True)
    jpack=get_pack(jp,out['JP']);apack=get_pack(a,out['A09H'])
    sequence=[]
    for k in sorted(jpack):
        if not k.startswith(('script','talk')) or not k.endswith('.dat'):continue
        try:
            t=k.startswith('talk');n,o,m=verify(jpack[k],t);nn,oo,mm=verify(apack[k],t)
            sequence.append({'name':k,'records':n,'counts_equal':n==nn,'offset_table_equal':o==oo,'non_offset_metadata_equal':m==mm,'binary_equal':jpack[k]==apack[k],'bounds_ok':True})
        except Exception as ex:sequence.append({'name':k,'bounds_ok':False,'error':repr(ex)})
    out['sequence']=sequence
    jt=tex(jp,out['JP']);at=tex(a,out['A09H'])
    out['textures']={'jp_count':len(jt),'a09h_count':len(at),'names_equal':set(jt)==set(at),'metadata_differences':[k for k in jt if k not in at or any(jt[k][x]!=at[k][x] for x in ['bytes','width','height','palette_field','header_sha256'])],'changed_content':[k for k in jt if k in at and jt[k]['sha256']!=at[k]['sha256']]}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(out,indent=2))
    print('Sequence checked:',len(sequence),'Textures checked:',len(jt),flush=True)

#!/usr/bin/env python3
"""V93-N01: exact 21-block plan (20 compiled, one blocked), S02 cumulative candidate.
Requires original ULJS00183 ISO, five Japanese START variants / 18 EDAT, Python 3, numpy and g++.
No original game data is shipped. Use a new output directory. Never use Python -O.
"""
import argparse, collections, concurrent.futures, hashlib, json, pathlib, re, shutil, struct, subprocess, sys, tempfile
HERE=pathlib.Path(__file__).resolve().parent
S02=HERE.parent/"v93_s02"
if not S02.exists(): S02=HERE
sys.path.insert(0,str(S02))
import apply_native as s02
m=s02.m
OLD=s02.OLD
PLAN_SHA="a870d5741b6f06ffa8f55c9374c1b63972efd7da7e34f70b8735d4b15b929853"
SPLITS_SHA="24ce8d50d8c94b6eb9a3874f88ed390d03962f1a20180579546fe1eb15ff1c57"
MASTER_BLOB="95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45"
PACK_SHA="9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812"
VIS=set("￥㍉⑫□△○×")
MARK=set("＄＃§￥㍉①②③④⑤⑥⑦⑧⑨⑩⑪⑫□△○×")
custom=dict(zip("áéíóúÁÉÍÓÚñÑüÜäàìùāō",range(0x40,0x54)))
custom.update(dict(zip("¡¿«»º—·",range(0x54,0x5b))))
custom["–"]=0x5b
codes={c:bytes([0xf0,n]) for c,n in custom.items()}
codes.update({"−":bytes.fromhex("817c")})
inv={v:k for k,v in codes.items()}
def packrows(b):
 n=struct.unpack_from('<I',b,12)[0]
 return [(16+44*i,b[16+44*i:48+44*i].split(b'\0')[0].decode(),*struct.unpack_from('<III',b,48+44*i)) for i in range(n)]


def unpack(b):return {n:b[o:o+l] for _,n,o,l,_ in packrows(b)}


def rec(b,i):
 n,mn=struct.unpack_from('<II',b);base=8+32*n
 h=struct.unpack_from('<III10H',b,8+32*i)
 off=base+h[0];end=base+struct.unpack_from('<I',b,8+32*(i+1))[0] if i+1<n else len(b)
 return h,off,b[off:end]


def groups(body):
 ls=[]
 for mt in re.finditer(rb'\x01([^\x00\x01-\x1f]+)\x00',body):
  try:s=mt[1].decode('cp932')
  except UnicodeDecodeError:continue
  ls.append((mt.start(),mt.end(),s))
 return ls


def char(c):
 b=codes[c] if c in codes else c.encode('cp932')
 assert inv.get(b,b.decode('cp932'))==c,repr(c)
 return b


def width(c):
 b=char(c)
 i=b[0]-31 if len(b)==1 else 96+(b[0]-0x81 if b[0]<0xe0 else b[0]-0xe0+31)*192+b[1]-0x40
 g=struct.unpack_from('<H',font['fontB.fnt'],2*i)[0]
 met=struct.unpack_from('<H',font['fontB.ftd'],2*i)[0]
 assert g or c in ' \u3000',f'missing glyph {c!r}'
 v=14-(met>>8);assert 0<v<=14,repr(c)
 return v


def marker(s):return ''.join(c for c in s if c in MARK)


def layout(text,minimum,blanks=()):
 assert text and all(text.split(' ')) and not set(marker(text))-VIS,'dynamic/whitespace'
 units=[]
 for word in text.split(' '):
  if units and len(word)==1 and word in VIS:units[-1]+=' '+word
  else:units.append(word)
 ls=[];line=''
 for word in units:
  assert sum(map(width,word))<=272, 'long word'
  t=line+' '+word if line else word
  if sum(map(width,t))<=272:line=t
  else:ls.append(line);line=word
 ls.append(line)
 # preserve blank filler lines on the final original visual group; no extra page for filler
 pages=[ls[i:i+3] for i in range(0,len(ls),3)]
 while len(pages)<minimum:
  i=next((i for i,x in enumerate(pages) if len(x)>1),None)
  if i is not None:
   x=pages[i];pages[i:i+1]=[x[:-1],x[-1:]];continue
  i=next((i for i,x in enumerate(pages) if len(x[0].split(' '))>1),None)
  assert i is not None,'cannot preserve page count'
  words=pages[i][0].split(' ');cut=len(words)//2
  while cut and len(words[cut])==1 and words[cut] in VIS:cut-=1
  assert cut>0,'orphan icon'
  pages[i:i+1]=[[' '.join(words[:cut])],[' '.join(words[cut:])]]
 assert ' '.join(x for p in pages for x in p)==text
 if blanks:
  assert len(pages[-1])+len(blanks)<=3,'blank filler overflow'
  pages[-1].extend(blanks)
 assert all(sum(map(width,x))<=272 for p in pages for x in p)
 return pages


def encode_pages(pages):
 return b'\x02'.join(b''.join(b'\x01'+b''.join(map(char,l))+b'\x00' for l in p) for p in pages)


def compile_rec(old,row):
 key,jp,es,fn=row
 assert m.fnv('\n'.join(es))==fn and len(jp)==len(es)
 ls=groups(old);i=0;patches=[];page_count=0;original_pages=0
 for j,((n,h),t) in enumerate(zip(jp,es)):
  g=ls[i:i+n];assert len(g)==n and m.fnv('\n'.join(x[2] for x in g))==h,'JP fingerprint'
  i+=n
  chunks=[[g[0]]]
  for x,y in zip(g,g[1:]):
   gap=old[x[1]:y[0]]
   if gap in (b'',b'\x02'):chunks[-1].append(y)
   else:chunks.append([y])
  parts=splits.get(key,{}).get(j,[t])
  assert len(chunks)==len(parts) and ' '.join(parts)==t,'opaque boundary'
  for ch,s in zip(chunks,parts):
   p,z=ch[0][0],ch[-1][1]
   blank=[]
   for x in reversed(ch):
    if x[2].strip():break
    blank.insert(0,x[2])
   assert all(x[2].strip() for x in ch[:len(ch)-len(blank)]),'embedded blank'
   assert marker(''.join(x[2] for x in ch))==marker(s),'marker order'
   s=re.sub(r'\[([￥㍉⑫□△○×])\]',r'\1',s)
   assert not re.search(r'\[[^]]+\]',s),'unresolved editorial annotation'
   minimum=1+sum(old[x[1]:y[0]]==b'\x02' for x,y in zip(ch,ch[1:]))
   pages=layout(s,minimum,blank)
   # nonstandard terminal 09: preserve the original wait count
   if old[z:z+1]==b'\x09':assert len(pages)==minimum,'timed group page count'
   new=encode_pages(pages)
   # exact codec roundtrip incl all retained blank lines
   def dec(b):
    out=[];q=0
    while q<len(b):
     n=2 if 0x81<=b[q]<=0x9f or 0xe0<=b[q]<=0xfc else 1
     ch=b[q:q+n];out.append(inv.get(ch,ch.decode('cp932')));q+=n
    return ''.join(out)
   recovered=[[dec(l[1:]) for l in pg.split(b'\0')[:-1]] for pg in new.split(b'\x02')]
   assert recovered==pages,'codec loss'
   patches.append((p,z,new,pages,minimum))
   page_count+=len(pages);original_pages+=minimum
 assert i==len(ls),'extra lines'
 cursor=0;out=bytearray();delta=[]
 for p,z,new,pages,minimum in patches:
  assert p>=cursor
  out.extend(old[cursor:p]);q=len(out);out.extend(new)
  delta.append({'offset':p,'patched_offset':q,'old_hex':old[p:z].hex(),'new_hex':new.hex(),'pages':pages,'original_pages':minimum})
  cursor=z
 out.extend(old[cursor:]);out=bytes(out);rev=out
 for x in reversed(delta):
  p=x['patched_offset'];new=bytes.fromhex(x['new_hex']);src=bytes.fromhex(x['old_hex'])
  assert rev[p:p+len(new)]==new;rev=rev[:p]+src+rev[p+len(new):]
 assert rev==old,'reverse failed'
 return out,delta,original_pages,page_count


def rebuild_talk(b,changes):
 n=struct.unpack_from('<I',b)[0];base=8+32*n;h=bytearray(b[:base]);first=struct.unpack_from('<I',b,8)[0];body=bytearray(b[base:base+first])
 for i in range(n):
  _,_,old=rec(b,i);struct.pack_into('<I',h,8+32*i,len(body));body.extend(changes.get(i,old))
 out=bytes(h+body)
 for i in range(n):
  a,_,old=rec(b,i);aa,_,new=rec(out,i);assert a[1:]==aa[1:] and new==changes.get(i,old)
 return out


def rebuild_pack(b,changes):
 rr=packrows(b);out=bytearray(b[:rr[0][2]])
 for t,n,o,l,aux in rr:
  out.extend(b'\0'*(-len(out)%2048));dat=changes.get(n,b[o:o+l])
  struct.pack_into('<II',out,t+32,len(out),len(dat));out.extend(dat)
 result=bytes(out);assert unpack(result)=={**unpack(b),**changes}
 for t,n,o,l,aux in rr:assert result[t:t+32]==b[t:t+32] and struct.unpack_from('<I',result,t+40)[0]==aux
 return result


def relocate_many(src,dst,replacements):
 rows=m.iso_members(src);size=src.stat().st_size;assert size%32768==0 and m.file_sha(src)==m.ISO_SHA
 mapping={n:(n,l,z,p) for n,l,z,p in rows}
 shutil.copyfile(src,dst);modified=[];intervals=[(16*2048+80,16*2048+88)]
 with dst.open('r+b') as f:
  f.seek(size)
  for n,new in replacements.items():
   _,old_lba,old_len,pos=mapping[n];f.seek(0,2);off=f.tell();assert off%32768==0
   f.write(new);f.write(b'\0'*(-len(new)%32768));end=f.tell()
   lba=off//2048;f.seek(pos+2);f.write(struct.pack('<I',lba)+struct.pack('>I',lba)+struct.pack('<I',len(new))+struct.pack('>I',len(new)))
   modified.append((n,lba,len(new),pos));intervals.append((pos+2,pos+18))
  end=dst.stat().st_size//2048
  f.seek(16*2048+80);f.write(struct.pack('<I',end)+struct.pack('>I',end))
 repl={x[0]:x for x in modified};assert m.iso_members(dst)==[repl.get(x[0],x) for x in rows]
 with dst.open('rb') as f:
  for n,l,z,p in modified:
   f.seek(l*2048);assert f.read(z)==replacements[n]
 # recover original prefix with only directory changes substituted
 h=hashlib.sha256();cursor=0
 with dst.open('rb') as f,src.open('rb') as g:
  for lo,hi in sorted(intervals):
   while cursor<lo:
    b=f.read(min(4<<20,lo-cursor));assert b;h.update(b);cursor+=len(b)
   g.seek(lo);h.update(g.read(hi-lo));f.seek(hi);cursor=hi
  while cursor<size:
   b=f.read(min(4<<20,size-cursor));assert b;h.update(b);cursor+=len(b)
 assert h.hexdigest()==m.ISO_SHA
 return {'sha256':m.file_sha(dst),'bytes':dst.stat().st_size,'resources':modified,'reverse_exact':True}



def readpin(path,sha):
 b=path.read_bytes();assert m.sha(b)==sha, f"wrong hash: {path}"
 return json.loads(b)
def main():
 global font,splits
 assert __debug__,"Do not run with -O"
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("iso",type=pathlib.Path);ap.add_argument("dlc",type=pathlib.Path);ap.add_argument("output",type=pathlib.Path)
 a=ap.parse_args();assert not a.output.exists() and m.file_sha(a.iso)==m.ISO_SHA
 plan=readpin(HERE/"PLAN.json",PLAN_SHA)
 splits={k:{int(i):v for i,v in d.items()} for k,d in readpin(HERE/"SPLITS.json",SPLITS_SHA).items()}
 expected=json.loads((HERE/"NARRATIVE_QA.json").read_text())
 start,start_entry,rows=m.extract_iso(a.iso)
 pack_entry=next(x for x in rows if x[0].endswith("/SCRIPTPACK.DAT"))
 with a.iso.open("rb") as f:
  f.seek(pack_entry[1]*2048);pack=f.read(pack_entry[2])
 assert m.sha(pack)==PACK_SHA
 raw=m.decode(start);base=m.assets(raw)
 recipe=json.loads((OLD/"font_recipe.json").read_text())
 font=m.patch_font(base,recipe)
 sysplan=readpin(OLD/"system_plan.json",m.PLAN_SHA)
 archives={"pack":pack,"base":raw};ssources={"base":start};eds={}
 for lo,hi,hs,he,*_ in m.VARIANTS:
  label=f"dlc{lo:02d}";b=(a.dlc/f"DL_JP_{lo:02d}.EDAT").read_bytes()
  assert m.sha(b)==he
  assert all((a.dlc/f"DL_JP_{i:02d}.EDAT").read_bytes()==b for i in range(lo,hi))
  _,p,n,_=m.edat_entries(b)["start_jp.lzs"];ss=b[p:p+n];assert m.sha(ss)==hs
  ssources[label]=ss;archives[label]=m.decode(ss);eds[label]=b
 pb=(a.dlc/"PARAM.PBP").read_bytes();assert m.sha(pb)==m.PBP_SHA
 members={label:unpack(b) if label=="pack" else m.assets(b) for label,b in archives.items()}
 loc=collections.defaultdict(list);bybody=collections.defaultdict(list)
 for label,mm in members.items():
  for n,b in mm.items():
   if not re.fullmatch(r"talk\d+(?:_jp)?\.dat",n):continue
   for i in range(struct.unpack_from("<I",b)[0]):
    h,o,old=rec(b,i);loc[n,i,h[1],o].append((label,old));bybody[h[1],old].append((label,n,i,o))
 changes=collections.defaultdict(lambda:collections.defaultdict(dict));reverse=collections.defaultdict(lambda:collections.defaultdict(dict))
 report=[];expect={x["key"]:x for x in expected["entries"]}
 assert len(plan)==len(expect)==21
 for row in plan:
  k=row[0];sec,ev,n,i,o=k.split("|");ev,i,o=int(ev),int(i),int(o,16)
  e=expect[k];sources=loc[n,i,ev,o];assert sources and len({old for _,old in sources})==1
  old=sources[0][1]
  if e["status"]=="blocked":
   try:compile_rec(old,row)
   except AssertionError as err:assert str(err)==e["reason"]
   else:raise ValueError("Expected block unexpectedly compiled")
   report.append({"key":k,"status":"blocked","reason":e["reason"]});continue
  new,delta,op,np=compile_rec(old,row);assert old!=new
  cp=bybody[ev,old]
  assert m.sha(old)==e["old_sha256"] and m.sha(new)==e["new_sha256"]
  assert [list(x) for x in cp]==e["copies"] and (op,np)==(e["original_pages"],e["new_pages"])
  for label,n,i,o in cp:
   assert i not in changes[label][n];changes[label][n][i]=new;reverse[label][n][i]=old
  report.append({"key":k,"status":"compiled","delta":delta})
 assert {label:sum(map(len,mm.values())) for label,mm in changes.items()}==expected["counts"]
 out_raw={}
 for label,b in archives.items():
  mm=members[label];ch=changes[label];rr=reverse[label]
  ts={n:rebuild_talk(mm[n],d) for n,d in ch.items()}
  rebuild=rebuild_pack if label=="pack" else m.rebuild
  out=rebuild(b,ts)
  assert rebuild(out,{n:rebuild_talk(ts[n],d) for n,d in rr.items()})==b
  assert m.sha(out)==expected["archives"][label]["patched_sha256"]
  out_raw[label]=out
 a.output.mkdir();(a.output/"DLC").mkdir()
 with tempfile.TemporaryDirectory() as tmp:
  exe=pathlib.Path(tmp)/"compress"
  subprocess.run(["g++","-O3","-std=c++17",str(S02/"compress.cpp"),"-o",str(exe)],check=True)
  def one(k):
   ss=ssources[k];assert m.encode(ss,archives[k],exe)==ss
   s,q=m.patch(ss,base,sysplan,recipe,exe,True)
   sd=m.decode(s);old=m.assets(sd)["talk00.dat"];nt=m.assets(out_raw[k])["talk00.dat"]
   assert old==members[k]["talk00.dat"]
   nd=m.rebuild(sd,{"talk00.dat":nt});z=m.encode(ss,nd,exe)
   s02.guard(z);assert m.decode(z)==nd and m.rebuild(nd,{"talk00.dat":old})==sd
   ex=expected["system_plus_narrative"][k]
   assert m.sha(s)==ex["system_sha256"] and m.sha(nd)==ex["raw_sha256"] and m.sha(z)==ex["sha256"]
   return k,z
  with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
   merged=dict(pool.map(one,ssources))
 iso=relocate_many(a.iso,a.output/"V93_N01_TEST.iso",{start_entry[0]:merged["base"],pack_entry[0]:out_raw["pack"]})
 assert iso["sha256"]==expected["iso"]["sha256"]
 outdlc=a.output/"DLC";edat_expected={x["file"]:x["sha256"] for x in expected["edats"]}
 for lo,hi,*_ in m.VARIANTS:
  label=f"dlc{lo:02d}";z=m.edat_replace(eds[label],merged[label])
  for i in range(lo,hi):
   n=f"DL_JP_{i:02d}.EDAT";assert m.sha(z)==edat_expected[n];(outdlc/n).write_bytes(z)
 (outdlc/"PARAM.PBP").write_bytes(pb)
 (a.output/"QA.json").write_text(json.dumps({"iso":iso,"counts":expected["counts"],"entries":report,"runtime_certified":False},ensure_ascii=False,indent=2)+"\n")
 print(json.dumps({"iso":iso,"blocks":20,"physical":100,"blocked":1,"runtime_certified":False},indent=2))
if __name__=="__main__":main()

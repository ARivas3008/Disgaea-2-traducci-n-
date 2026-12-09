#!/usr/bin/env python3
"""RC12O isolated names patch. Usage: python apply_names.py original.iso ULJS00183_EBOOT.BIN output.iso"""
import hashlib,json,struct,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
M=json.loads((ROOT/"manifest.json").read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def hash_file(path):
 h=hashlib.sha256()
 with path.open("rb") as f:
  while b:=f.read(4*1024*1024):h.update(b)
 return h.hexdigest()
def offset(b,addr,size):
 assert b[:4]==b"\x7fELF" and b[4:6]==b"\x01\x01"
 p=struct.unpack_from("<I",b,28)[0];entry,n=struct.unpack_from("<HH",b,42)
 for i in range(n):
  t,fo,v,_,sz,_,_,_=struct.unpack_from("<8I",b,p+i*entry)
  if t==1 and v<=addr and addr+size<=v+sz:return fo+addr-v
 raise ValueError("VA not mapped")
def patch_elf(b):
 for c in M["checks"]:
  p=offset(b,c["va"],c["size"]);assert sha(b[p:p+c["size"]])==c["sha256"],hex(c["va"])
 r=bytes.fromhex(M["renderer_target_hex"]);assert sha(r)==M["renderer_target_sha256"]
 p=offset(b,M["renderer_start"],len(r));assert sha(b[p:p+len(r)])==M["renderer_preimage_sha256"]
 return b[:p]+r+b[p+len(r):]
def main():
 iso,elf,out=map(Path,sys.argv[1:4])
 assert out.resolve()!=iso.resolve() and not out.exists()
 assert iso.stat().st_size==854360064 and hash_file(iso)==M["original_iso_sha256"],"ISO original completa requerida"
 b=elf.read_bytes();assert sha(b)==M["decrypted_eboot_sha256"]
 patched=patch_elf(b);assert sha(patched)==M["target_original_elf_sha256"]
 txp=(ROOT/"name_ES_RC12O.txp").read_bytes();assert len(txp)==32848 and sha(txp)==M["texture_sha256_target"]
 with iso.open("rb") as f:
  f.seek(65536);assert sha(f.read(len(b)))==M["encrypted_eboot_sha256"]
  f.seek(520048640);assert sha(f.read(len(txp)))==M["texture_sha256_original"]
 tmp=out.with_name(out.name+".tmp");assert not tmp.exists()
 try:
  shutil.copyfile(iso,tmp)
  with tmp.open("r+b") as f:
   f.seek(65536);f.write(patched)
   f.seek(520048640);f.write(txp)
   f.flush()
   f.seek(65536);assert f.read(len(patched))==patched
   f.seek(520048640);assert f.read(len(txp))==txp
  tmp.rename(out)
 except BaseException:
  tmp.unlink(missing_ok=True);raise
 print("RC12O nombres aislados:",hash_file(out))
if __name__=="__main__":main()

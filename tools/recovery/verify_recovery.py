#!/usr/bin/env python3
"""Verify the archived recovery inventory, optionally extract ANM packages without overwrites."""
import argparse, hashlib, json, pathlib, zipfile

ROOT=pathlib.Path(__file__).resolve().parents[2]
def blob(b):
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def verify(root, extract=None):
    manifest=json.loads((root/'tools/recovery/INVENTORY.json').read_text())
    for group in ('recovered_exact_blobs','n01_dependencies'):
        for name,expected in manifest[group].items():
            actual=blob((root/name).read_bytes())
            if actual!=expected: raise ValueError(f'{name}: {actual} != {expected}')
    for pkg in manifest['graphical_archives']:
        p=root/pkg['path']; b=p.read_bytes()
        if len(b)!=pkg['bytes'] or hashlib.sha256(b).hexdigest()!=pkg['sha256'] or blob(b)!=pkg['git_blob_sha1']:
            raise ValueError(f'Package mismatch: {p}')
        with zipfile.ZipFile(p) as z:
            infos=z.infolist()
            rows=[dict(path=i.filename,bytes=i.file_size,crc32=f'{i.CRC:08x}') for i in infos]
            if rows!=pkg['members'] or z.testzip() is not None: raise ValueError(f'ZIP mismatch: {p}')
            if extract is not None:
                base=extract/p.stem
                for i in infos:
                    q=pathlib.PurePosixPath(i.filename)
                    if q.is_absolute() or '..' in q.parts or '\\' in i.filename: raise ValueError(i.filename)
                    target=base.joinpath(*q.parts)
                    if not target.resolve().is_relative_to(base.resolve()): raise ValueError(i.filename)
                    if i.is_dir(): target.mkdir(parents=True,exist_ok=True); continue
                    data=z.read(i)
                    if target.exists():
                        if target.read_bytes()!=data: raise FileExistsError(target)
                    else:
                        target.parent.mkdir(parents=True,exist_ok=True)
                        with target.open('xb') as f: f.write(data)
    print(f"Verified {manifest['graphical_archive_count']} ZIPs, {manifest['graphical_member_count']} ZIP entries, and all pinned recovery files")
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=pathlib.Path,default=ROOT)
    p.add_argument('--extract',type=pathlib.Path)
    a=p.parse_args();verify(a.repo,a.extract)

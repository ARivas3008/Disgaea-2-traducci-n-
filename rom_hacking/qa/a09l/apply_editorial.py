#!/usr/bin/env python3
"""Apply reviewed exact line changes to V90_P09; output a new file, never overwrite the base."""
import argparse,json,pathlib
p=argparse.ArgumentParser();p.add_argument('source',type=pathlib.Path);p.add_argument('destination',type=pathlib.Path);a=p.parse_args()
assert a.source.resolve()!=a.destination.resolve() and not a.destination.exists()
original=a.source.read_bytes();bom=original.startswith(b'\xef\xbb\xbf')
lines=original.decode('utf-8-sig').splitlines(keepends=True)
edits=json.loads(pathlib.Path(__file__).with_name('editorial_overrides.json').read_text(encoding='utf8'))
for row in edits:
 i=row['line']-1;old=lines[i].rstrip('\r\n');assert old==row['before'],(i+1,old)
 lines[i]=row['after']+lines[i][len(old):]
a.destination.write_bytes((b'\xef\xbb\xbf' if bom else b'')+''.join(lines).encode('utf8'))
print(f'{len(edits)} line edits applied.')

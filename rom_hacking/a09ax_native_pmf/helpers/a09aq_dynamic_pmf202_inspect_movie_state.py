#!/usr/bin/env python3
"""Read post-movie counters from a private PPSSPP 2.0.2 state; no mutation."""
import pathlib,sys,struct,json,zstandard
p=pathlib.Path(sys.argv[1]);b=p.read_bytes()
assert b[16:23]==b'v2.0.2\0' and b[176:180]==b'\x28\xb5\x2f\xfd'
a=zstandard.ZstdDecompressor().decompress(b[176:])
assert a[:9]==b'SaveStart' and a[64:70]==b'Memory'
def u(x):return struct.unpack_from('<I',a,x-0x08000000+0x60)[0]
print(json.dumps({'state':u(0x08ad2fdc),'selected_movie':u(0x08d3d130),'video_active':u(0x08bb748c)&255,'displayed_frames':u(0x08bb74a0),'skip_flag':u(0x08bb74cc),'previous_button_mask':u(0x08bb74d8),'button_mask':u(0x08bb74dc)},indent=2))


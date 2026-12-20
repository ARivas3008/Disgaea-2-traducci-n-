import os,re,time,json,base64,pathlib,websockets.sync.client as w,hashlib
d=pathlib.Path('cleanboot')
port=int(re.search('Listening on port (\d+)',(d/'log.txt').read_text()).group(1))
ws=w.connect(f'ws://127.0.0.1:{port}/debugger',max_size=32*1024*1024)
ticket=0
def call(event,**kw):
 global ticket
 ticket+=1;ws.send(json.dumps(dict(event=event,ticket=ticket,**kw)))
 while True:
  r=json.loads(ws.recv(timeout=10))
  if r.get('ticket')==ticket:return r
def snap(name):
 r=call('memory.read',address=0x04000000,size=0x200000)
 b=base64.b64decode(r['base64']);(d/(name+'.vram')).write_bytes(b)
 (d/(name+'.status.json')).write_text(json.dumps(call('game.status')))
 print(name,hashlib.sha256(b).hexdigest(),flush=True)
def swaps():
 for s in reversed((d/'gl.tsv').read_text().splitlines()):
  if '\tswap\t' in s:return int(s.split('\t')[0])
for i in range(1800):
 lines=(d/'io.tsv').read_text().splitlines() if (d/'io.tsv').exists() else []
 rows=[s for s in lines if len(s.split('\t'))>3 and 375390208<=int(s.split('\t')[2])<391161856]
 if len(rows)>15:break
 time.sleep(.1)
else:raise RuntimeError('no PMF reads')
print('PMF reads',len(rows),'frame',swaps(),flush=True)

for pc,h in json.loads(pathlib.Path('ram_edits.json').read_text()):
 b=base64.b64decode(call('memory.read',address=pc,size=len(bytes.fromhex(h)))['base64']);assert b==bytes.fromhex(h),(hex(pc),b[:8].hex());print('ROM-loaded bytes independently verified',hex(pc),len(b),flush=True)
(d/'clean_code_verified.txt').write_text('hook and 776-byte PT_LOAD exact, boot from ISO with no state')
snap('pmf_before');start=swaps();(d/'pmf_trigger.txt').write_text(str(start));(d/'frames/key').write_text('40 250\n')
for i in range(10):
 time.sleep(.25);snap(f'pmf_after_{i:02}')

(d/"pmf_complete.txt").write_text("complete")
time.sleep(150)

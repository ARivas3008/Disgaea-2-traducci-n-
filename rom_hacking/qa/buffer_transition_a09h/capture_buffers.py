import asyncio,websockets,json,sys,time,base64
from pathlib import Path
D=Path(sys.argv[1]);port=int(sys.argv[2]);start=time.monotonic()
async def call(w,event,**params):
 ticket=str(time.monotonic_ns())
 await w.send(json.dumps({'event':event,'ticket':ticket,**params}))
 while True:
  a=json.loads(await asyncio.wait_for(w.recv(),10))
  if a.get('ticket')==ticket:return a
async def change(w,event,target):
 await w.send(json.dumps({'event':event}))
 for i in range(30):
  status=await call(w,'cpu.status')
  if status.get('stepping')==target:return status
  await asyncio.sleep(.025)
 return status
def frame():
 try:return int((D/'gl.tsv').read_text().splitlines()[-1].split()[0])
 except Exception:return 0
def say(*a):print(round(time.monotonic()-start,2),*a,flush=True)
async def sample(w,name):
 before=frame()
 a=await change(w,'cpu.stepping',True)
 say(name,'step',a)
 try:
  for event in ['gpu.buffer.renderColor','memory.read']:
   args={'type':'base64'} if event.startswith('gpu') else {'address':0x04000000,'size':0x200000}
   a=await call(w,event,**args)
   (D/f'{name}_{event}.json').write_text(json.dumps({k:v for k,v in a.items() if k not in ('base64','uri','data')}))
   say(name,event,{k:len(v) if isinstance(v,str) and len(v)>500 else v for k,v in a.items()})
   for key in ('base64','uri','data'):
    if key in a and isinstance(a[key],str):
     val=a[key].split(',',1)[-1] if key=='uri' else a[key]
     try:(D/f'{name}_{event}.bin').write_bytes(base64.b64decode(val))
     except Exception:pass
 finally:
  say(name,'resume',await change(w,'cpu.resume',False),'frame',before,frame())
async def main():
 for attempt in range(60):
  try:w=await websockets.connect(f'ws://127.0.0.1:{port}/debugger',subprotocols=['debugger.ppsspp.org'],open_timeout=1,max_size=32*1024*1024,proxy=None);break
  except Exception as e: await asyncio.sleep(.5)
 else:say('could not connect');return
 async with w:
  say('connected')
  while time.monotonic()-start<180:
   try:
    ls=(D/'io.tsv').read_text().splitlines()
    fr=[int(l.split()[0]) for l in ls if 375390208<=int(l.split()[2])<391161856]
   except Exception:fr=[]
   if fr and frame()>=fr[0]+65:break
   await asyncio.sleep(.15)
  else:say('PMF not reached');return
  say('PMF frame',frame(),'first read',fr[0])
  await sample(w,'before_skip')
  f=frame()
  (D/'frames'/'key').write_text('40 140')
  say('start sent at',f)
  for i,delta in enumerate([2,4,8,12,25]):
   while frame()<f+delta:await asyncio.sleep(.03)
   await sample(w,f'after_{i}_{frame()}')
   f=frame()
  say('done',frame())
asyncio.run(main())

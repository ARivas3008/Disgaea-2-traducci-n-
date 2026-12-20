import struct,pathlib,websockets.sync.client as w, time,json,base64,sys,re
d=pathlib.Path(sys.argv[1]);port=int(sys.argv[2]); patch=sys.argv[3]=='patch';d.joinpath('lists').mkdir(exist_ok=True)
for i in range(100):
 try:
  ws=w.connect(f'ws://127.0.0.1:{port}/debugger',open_timeout=1,max_size=100*1024*1024);break
 except Exception:time.sleep(.3)
else: raise RuntimeError('connection failed')
ticket=0; pending=[]
def call(event,**args):
 global ticket
 ticket+=1;n=ticket
 ws.send(json.dumps(dict(event=event,ticket=n,**args)))
 while True:
  r=json.loads(ws.recv(timeout=20))
  if r.get('ticket')==n:
   if r.get('event')=='error':raise RuntimeError(r)
   return r
  if r.get('event')=='cpu.stepping':pending.append(r)
def step():
 if pending:return pending.pop(0)
 while True:
  r=json.loads(ws.recv(timeout=25))
  if r.get('event')=='cpu.stepping':return r
def swaps():
 try:
  lines=d.joinpath('gl.tsv').read_text().splitlines()
  return int(lines[-1].split('\t')[0])
 except:return 0
def mem(a,n):
 r=call('memory.read',address=a,size=n)
 b=r.get('base64')
 if b is None:
  print('mem result',str(r)[:150],flush=True); b=r.get('data')
 return base64.b64decode(b)
print('connected',flush=True)
for i in range(100):
 try:
  r=call('game.status')
  if swaps()>10:break
 except Exception as e:print(str(e)[:200],flush=True)
 time.sleep(.3)
print('status',str(r)[:600], 'frame',swaps(),flush=True)
addr=0x0883550c
call('cpu.breakpoint.add',address=addr,enabled=True)
log=[];start=None
for i in range(105):
 e=step()
 r=call('cpu.getAllRegs');g=dict(zip(r['categories'][0]['registerNames'],r['categories'][0]['uintValues']))
 n=swaps();pc=g['pc'];a=g.get('s0');v=g.get('v0')
 if i==0:
  print('break',e,'gpr',g,flush=True)
  start=n
  d.joinpath('trigger.txt').write_text(str(n))
  d.joinpath('frames/key').write_text('115 50\n')
  call('input.buttons.send',buttons={'circle':True})
 if i==3:call('input.buttons.send',buttons={'circle':False})
 row=dict(i=i,swap=n,pc=pc,s0=a,v0=v,ticks=e.get('ticks'))
 if a is not None and 0x08000000<=a<0x0a000000:
  size=min(0x28000,max(512,v if 0<v<0x28000 else 0x4000))
  try:
   b=mem(a,size);(d/'lists'/f'{i:03}_{n:06}_{a:08x}.bin').write_bytes(b)
   row['size']=len(b)
   words=list(struct.unpack('<'+'I'*(len(b)//4),b[:len(b)//4*4]))
   for j in range(12,len(words)-5):
    # Strict signature: final untextured alpha-254 black quad and adjacent symmetric texture filter commands.
    if words[j-8:j-3]==[0x23000000,0x1e000000,0x53000000,0x55000000,0x580000fe] and words[j-3]==0x12800102 and words[j-2]==0x10080000 and words[j]&0xffffffff==0x04040004 and words[j+1:j+6]==[0x53000007,0x1e000001,0x23000001,0x55ffffff,0x580000ff]:
     row['fade_quad']=hex(a+j*4)
     if patch:
      before=a+(j-8)*4;after=a+(j+3)*4
      call('memory.write_u32',address=before,value=0x23000000)
      call('memory.write_u32',address=after,value=0x23000001)
      row['depth_disabled_then_restored']=[hex(before),hex(after)]
     break
  except Exception as ex:row['error']=str(ex)
 log.append(row);(d/'trace.json').write_text(json.dumps(log,indent=2))
 if i%10==0:print(i,'frame',n,'s0',hex(a or 0),'v0',v,flush=True)
 ws.send(json.dumps({'event':'cpu.resume'}))
call('cpu.breakpoint.remove',address=addr)
ws.close();print('finished',flush=True)


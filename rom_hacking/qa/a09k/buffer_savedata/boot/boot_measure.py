import os,sys,subprocess,time,json,pathlib,psutil,threading
from websockets.sync.client import connect
import base64
BASE=pathlib.Path.cwd();R=pathlib.Path('../../../a09e/runtime').resolve();A=R/'AppDir';L=A/'shared/lib'
procs={}
def rex(c,e):
 c.send(json.dumps(e));deadline=time.monotonic()+4
 while time.monotonic()<deadline:
  r=json.loads(c.recv(timeout=max(.1,deadline-time.monotonic())))
  if (r.get('ticket')==e.get('ticket')) or (e['event']=='cpu.stepping' and r.get('event')=='cpu.stepping'):return r
def test(tag,iso):
 d=BASE/tag;d.mkdir(exist_ok=True);(d/'frames').mkdir(exist_ok=True);(d/'cfg').mkdir(exist_ok=True)
 (d/'config.ini').write_text('[General]\nRemoteDebuggerOnStartup = True\nRemoteDebuggerLocal = True\n[Graphics]\nInternalResolution = 1\nFrameSkip = 0\nAutoFrameSkip = False\nSkipBufferEffects = False\nPostShader = Off\nVSync = False\nTextureFiltering = 1\n[CPU]\nJit = True\nFastMemoryAccess = True\n[Sound]\nEnable = False\n[SystemParam]\nPSPModel = 1\n')
 env=dict(os.environ,SDL_VIDEODRIVER='offscreen',SDL_AUDIODRIVER='dummy',LIBGL_ALWAYS_SOFTWARE='1',QA_DIR=str(d/'frames'),HOME=str(d/'cfg'),XDG_CONFIG_HOME=str(d/'cfg'),LP_NUM_THREADS='2')
 p=subprocess.Popen([str(L/'ld-linux-x86-64.so.2'),'--library-path',str(L),'--preload',str(BASE/'capture.so'),str(A/'shared/bin/PPSSPPSDL'),str(pathlib.Path(iso).resolve()),'--graphics=opengl','--appendconfig='+str(d/'config.ini'),'--xres','480','--yres','272','-j','--log='+str(d/'ppsspp.log')],cwd=BASE.parents[1],env=env,stdout=open(d/'console.log','w'),stderr=subprocess.STDOUT)
 procs[tag]=p
 try:
  for i in range(400):
   ports=[x.laddr.port for x in psutil.Process(p.pid).net_connections('inet') if x.status=='LISTEN']
   if ports:break
   time.sleep(.02)
  with connect('ws://127.0.0.1:'+str(ports[0])+'/debugger',subprotocols=['debugger.ppsspp'],open_timeout=3,close_timeout=1,max_size=16*1024*1024) as c:
   target=d/'frames/frame_000075.ppm'
   for i in range(2000):
    if target.exists():break
    time.sleep(.005)
   step=rex(c,{'event':'cpu.stepping','ticket':1,'stepping':True});st=rex(c,{'event':'cpu.status','ticket':2});v=rex(c,{'event':'memory.read','ticket':3,'address':0x04000000,'size':2097152})
   raw=base64.b64decode(v['base64']);assert len(raw)==2097152;(d/'check_vram.bin').write_bytes(raw)
   fr=sorted((d/'frames').glob('frame*.ppm'))[-1];fbo=rex(c,{'event':'gpu.buffer.renderColor','ticket':4,'type':'base64'})
   if fbo and isinstance(fbo.get('base64'),str):
    (d/'renderColor.png').write_bytes(base64.b64decode(fbo.pop('base64')))
   info=dict(target=75,last_captured=fr.name,step=step,status=st,renderColor=fbo)
   (d/'check.json').write_text(json.dumps(info,indent=2));print(tag,info,flush=True)
 except Exception as e:print(tag,'ERROR',repr(e),flush=True)
 finally:p.terminate();p.wait(timeout=8)
ts=[threading.Thread(target=test,args=x) for x in [('JP','../../../JP.iso'),('K','../../A09K.iso')]]
for t in ts:t.start()
for t in ts:t.join()

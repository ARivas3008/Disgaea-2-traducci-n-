import os,sys,subprocess,time,json,pathlib,psutil
R=pathlib.Path('../../a09e/runtime').resolve();A=R/'AppDir';L=A/'shared/lib';BASE=pathlib.Path.cwd()
for tag,iso in [('JP','../../JP.iso'),('K','../A09K.iso')]:
 d=BASE/tag;d.mkdir(exist_ok=True);(d/'frames').mkdir(exist_ok=True);(d/'cfg').mkdir(exist_ok=True)
 (d/'config.ini').write_text('[General]\nRemoteDebuggerOnStartup = True\nRemoteDebuggerLocal = True\n[Graphics]\nInternalResolution = 1\nFrameSkip = 0\nAutoFrameSkip = False\nSkipBufferEffects = False\nPostShader = Off\nVSync = False\nTextureFiltering = 1\n[CPU]\nJit = True\nFastMemoryAccess = True\n[Sound]\nEnable = False\n[SystemParam]\nPSPModel = 1\n')
 env=dict(os.environ,SDL_VIDEODRIVER='offscreen',SDL_AUDIODRIVER='dummy',LIBGL_ALWAYS_SOFTWARE='1',QA_DIR=str(d/'frames'),HOME=str(d/'cfg'),XDG_CONFIG_HOME=str(d/'cfg'),LP_NUM_THREADS='2')
 p=subprocess.Popen([str(L/'ld-linux-x86-64.so.2'),'--library-path',str(L),'--preload',str(BASE/'capture.so'),str(A/'shared/bin/PPSSPPSDL'),str(pathlib.Path(iso).resolve()),'--graphics=opengl','--appendconfig='+str(d/'config.ini'),'--xres','480','--yres','272','-j','--log='+str(d/'ppsspp.log')],cwd=BASE.parent,env=env,stdout=open(d/'console.log','w'),stderr=subprocess.STDOUT)
 (d/'pid').write_text(str(p.pid))
 time.sleep(1)
 print(tag,p.pid,flush=True)
worker=subprocess.Popen([sys.executable,str(BASE/"debug_worker.py")],cwd=BASE,stdout=open(BASE/"debug.log","w"),stderr=subprocess.STDOUT)
try:
 for i in range(360):
  if i%5==0:
   d={}
   for tag in ['JP','K']:
    pid=int((BASE/tag/'pid').read_text())
    try:d[tag]=[x.laddr.port for x in psutil.Process(pid).net_connections('inet') if x.status=='LISTEN']
    except Exception as e:d[tag]=str(e)
   (BASE/'ports.json').write_text(json.dumps(d));print('ports',d,flush=True)
  time.sleep(1)
finally:
 worker.terminate()
 for tag in ['JP','K']:
  try:psutil.Process(int((BASE/tag/'pid').read_text())).terminate()
  except:pass

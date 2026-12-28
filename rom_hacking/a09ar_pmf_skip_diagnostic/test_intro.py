#!/usr/bin/env python3
"""Boot AR from ISO without a state; verify introduction full on clean boot and normal skip with intentional input."""
import pathlib,subprocess,os,json,re,concurrent.futures,shutil,time
W=pathlib.Path(__file__).resolve().parents[1];BIN=W/'emulator202/AppDir/bin';D=W/'ar/runtime'
def go(press):
 root=D/('AR_intro_press' if press else 'AR_intro_idle');root.mkdir(exist_ok=True);cfg=root/'cfg';home=root/'home';cfg.mkdir(exist_ok=True);home.mkdir(exist_ok=True)
 shutil.copytree(W/'aq/statefixtures/intro/cfg/ppsspp',cfg/'ppsspp',dirs_exist_ok=True,ignore=shutil.ignore_patterns('PPSSPP_STATE','*.log','FailedGraphicsBackends.txt'))
 cmd=[str(BIN.parent/'lib/ld-linux-x86-64.so.2'),'--library-path',str(BIN.parent/'lib'),str(BIN.parent/'shared/bin/PPSSPPHeadless'),'--log','--loglevel=4','--memstick',str(cfg/'ppsspp'),'--timeout-emulated','150','--timeout-wall','180']
 if press:cmd+=['--press','20:8192:0.15']
 cmd+=[str(W/'A09AR.iso')]
 log=root/'run.log';t=time.monotonic()
 with log.open('w') as h:subprocess.run(cmd,stdout=h,stderr=subprocess.STDOUT,cwd=BIN,env={**os.environ,'HOME':str(home),'XDG_CONFIG_HOME':str(cfg),'XDG_DATA_HOME':str(home),'SDL_AUDIODRIVER':'dummy','SDL_AUDIO_DRIVER':'dummy','LP_NUM_THREADS':'1'},timeout=200)
 s=log.read_text(errors='replace');ms=re.findall(r'First timestamp: (\d+), Last timestamp: (\d+)',s);end=re.findall(r'Audio end reach\. pts: (\d+) dts: (\d+)',s);finish='sceMpegFinish()' in s
 result={'version':'A09AR','boot_no_state':True,'movie':'MOV00','press_circle_at_seconds':20 if press else None,'header_pts':list(map(int,ms[0])) if ms else None,'final_audio_pts':int(end[-1][0]) if end else None,'finish':finish,'full_playback':bool(ms and end and finish and int(end[-1][0])>=int(ms[0][1])-90000),'bad_memory':'SIGSEGV' in s,'wall_seconds':round(time.monotonic()-t,2)}
 print(result,flush=True);return result
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:results=list(ex.map(go,[False,True]))
 (W/'out/A09AR_INTRO_QA.json').write_text(json.dumps(results,indent=2)+'\n')

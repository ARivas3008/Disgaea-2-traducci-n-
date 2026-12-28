#!/usr/bin/env python3
"""Compare identical movies in AQ and diagnostic AR under deliberately injected skip input.
Private fixtures derived from a real post-vote state; no fixture distribution."""
import sys,pathlib,subprocess,os,json,re,concurrent.futures,shutil,time,struct,zstandard
from build_a09ar import START,OLD,NEW
W=pathlib.Path(__file__).resolve().parents[1];F=W/'aq/statefixtures';BIN=W/'emulator202/AppDir/bin';D=W/'ar/runtime';D.mkdir(exist_ok=True)
q=json.loads((W/'out/A09AQ_PMF_202_FINAL_QA.json').read_text())
def go(task):
 version,i,press=task;name=f'MOV{i:02}';v=next(x for x in q['movies'] if x['movie']==name)
 root=D/f'{version}_{name}_{"press" if press else "idle"}';root.mkdir(exist_ok=True);cfg=root/'cfg';home=root/'home';cfg.mkdir(exist_ok=True);home.mkdir(exist_ok=True)
 shutil.copytree(W/'runtime/AP202_USER/cfg/ppsspp',cfg/'ppsspp',dirs_exist_ok=True,ignore=shutil.ignore_patterns('PPSSPP_STATE','*.log','FailedGraphicsBackends.txt'))
 src=F/('AQ_POST_'+name+'.ppst');fixture=src
 if version=='AR':
  a=src.read_bytes();b=bytearray(zstandard.ZstdDecompressor().decompress(a[176:]));at=START-0x08000000+0x60
  assert b[at:at+len(OLD)]==OLD;b[at:at+len(NEW)]=NEW;h=bytearray(a[:176]);c=zstandard.ZstdCompressor(level=3).compress(b);struct.pack_into('<II',h,8,len(c),len(b));fixture=root/'lab.ppst';fixture.write_bytes(h+c)
 cmd=[str(BIN.parent/'lib/ld-linux-x86-64.so.2'),'--library-path',str(BIN.parent/'lib'),str(BIN.parent/'shared/bin/PPSSPPHeadless'),'--log','--loglevel=4','--state='+str(fixture),'--memstick',str(cfg/'ppsspp'),'--timeout-emulated',str(int(v['expected_seconds']+20)),'--timeout-wall','180']
 if press:cmd+=['--press','5:8192:0.15']
 cmd+=[str(W/f'A09{version}.iso')]
 log=root/'run.log';t=time.monotonic()
 with log.open('w') as h:subprocess.run(cmd,stdout=h,stderr=subprocess.STDOUT,cwd=BIN,env={**os.environ,'HOME':str(home),'XDG_CONFIG_HOME':str(cfg),'XDG_DATA_HOME':str(home),'SDL_AUDIODRIVER':'dummy','SDL_AUDIO_DRIVER':'dummy','LP_NUM_THREADS':'1'},timeout=200)
 s=log.read_text(errors='replace');ms=re.findall(r'First timestamp: (\d+), Last timestamp: (\d+)',s);end=re.findall(r'Audio end reach\. pts: (\d+) dts: (\d+)',s);finish='sceMpegFinish()' in s
 result={'version':version,'movie':name,'press_circle_at_seconds':5 if press else None,'header_pts':list(map(int,ms[0])) if ms else None,'final_audio_pts':int(end[-1][0]) if end else None,'finish':finish,'full_playback':bool(ms and end and finish and int(end[-1][0])>=int(ms[0][1])-90000),'bad_memory':'SIGSEGV' in s,'wall_seconds':round(time.monotonic()-t,2)}
 print(result,flush=True);return result
if __name__=='__main__':
 tasks=[('AQ',i,True) for i in (1,5)]+[('AR',i,True) for i in range(1,8)]
 results=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
  for f in concurrent.futures.as_completed([ex.submit(go,t) for t in tasks]):
   results.append(f.result());(W/'out/A09AR_PRESS_QA.json').write_text(json.dumps({'emulator':'PPSSPP 2.0.2 Linux x86_64','input':'Circle at 5 seconds of emulated runtime, not a reproduction of Android input','results':sorted(results,key=lambda a:(a['version'],a['movie']))},indent=2)+'\n')

#!/usr/bin/env python3
"""Private QA: test movie transition on actual A09AP post-vote state, exact PPSSPP 2.0.2.
Only the two game state variables are selected for each fixture. No ISO alteration."""
import sys,pathlib,subprocess,os,json,re,concurrent.futures,shutil,time,struct
R=pathlib.Path(__file__).resolve().parents[1];F=R/'aq/statefixtures';BIN=R/'emulator202/AppDir/bin';QA=R/'out/A09AQ_PMF_202_FINAL_QA.json'
q=json.loads((R/'out/A09AP_QA.json').read_text())
def go(i):
 name=f'MOV{i:02}';v=q['pmf'][name+'.PMF'];b=(R/'pmf_qa'/('AP_'+name+'.PMF')).read_bytes();expected=struct.unpack_from('>I',b,0x5c)[0] if False else None
 dur=v['timeline']['frames']/29.97;timeout=int(dur+25)
 d=F/name;d.mkdir(exist_ok=True)
 # isolate homes, config and memory sticks. The game state contains prior loaded data;
 # the distinct memory stick paths are copies of the matching savedata and DLC.
 cfg=d/'cfg';home=d/'home';cfg.mkdir(exist_ok=True);home.mkdir(exist_ok=True)
 shutil.copytree(R/'runtime/AP202_USER/cfg/ppsspp',cfg/'ppsspp',dirs_exist_ok=True,ignore=shutil.ignore_patterns('PPSSPP_STATE','*.log','FailedGraphicsBackends.txt'))
 cmd=[str(BIN.parent/'lib/ld-linux-x86-64.so.2'),'--library-path',str(BIN.parent/'lib'),str(BIN.parent/'shared/bin/PPSSPPHeadless'),'--log','--loglevel=4','--state='+str(F/('AQ_POST_'+name+'.ppst')),'--memstick',str(cfg/'ppsspp'),'--timeout-emulated',str(timeout),'--timeout-wall','180',str(R/'A09AQ.iso')]
 t=time.monotonic();log=F/(name+'_AQ_full202.log')
 with log.open('w') as h:subprocess.run(cmd,stdout=h,stderr=subprocess.STDOUT,cwd=BIN,env={**os.environ,'HOME':str(home),'XDG_CONFIG_HOME':str(cfg),'XDG_DATA_HOME':str(home),'SDL_AUDIODRIVER':'dummy','SDL_AUDIO_DRIVER':'dummy','LP_NUM_THREADS':'1'},timeout=200)
 s=log.read_text(errors='replace');ms=re.findall(r'First timestamp: (\d+), Last timestamp: (\d+)',s);end=re.findall(r'Audio end reach\. pts: (\d+) dts: (\d+)',s)
 finishes=s.count('sceMpegFinish()')
 result={'movie':name,'frames':v['timeline']['frames'],'expected_seconds':round(dur,3),'header_pts':list(map(int,ms[0])) if ms else None,'end_audio_pts':int(end[-1][0]) if end else None,'end_audio_dts':int(end[-1][1]) if end else None,'finish':finishes>0,'bad_memory':'SIGSEGV' in s,'success':bool(ms and end and finishes and int(end[-1][0])>=int(ms[0][1])-90000),'wall_seconds':round(time.monotonic()-t,2)}
 print(result,flush=True);return result
if __name__=='__main__':
 results=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  for fut in concurrent.futures.as_completed([pool.submit(go,i) for i in range(1,8)]):
   results.append(fut.result());QA.write_text(json.dumps({'ppsspp':'2.0.2','fixture':'actual post-vote state, selecting only dispatcher state 0x515 and movie index, not full vote for each','movies':sorted(results,key=lambda x:x['movie'])},indent=2)+'\n')

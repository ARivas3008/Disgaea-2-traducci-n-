import json,time,pathlib,base64,hashlib,traceback
from websockets.sync.client import connect
BASE=pathlib.Path.cwd()
def msg(c,e):
 c.send(json.dumps(e));deadline=time.monotonic()+6
 while True:
  r=json.loads(c.recv(timeout=max(.1,deadline-time.monotonic())))
  if r.get('event')==e['event'] or 'error' in r or r.get('event')=='error':return r
def probe(tag,port,requests,base):
 results=[]
 with connect('ws://127.0.0.1:'+str(port)+'/debugger',subprotocols=['debugger.ppsspp'],open_timeout=3,close_timeout=1,max_size=16*1024*1024) as c:
  for e in requests:
   try:
    z=msg(c,e)
    print(tag,e['event'],{k:(len(v) if isinstance(v,str) and len(v)>300 else v) for k,v in z.items()},flush=True)
    j={}
    for k,v in z.items():
     if isinstance(v,str) and len(v)>300:
      try:
       if v.startswith('data:'):raw=base64.b64decode(v.split(',',1)[1]);ext='png' if 'image/png' in v[:30] else 'bin'
       else:raw=base64.b64decode(v,validate=True);ext='bin'
       p=base.with_name(base.name+'_'+e['event'].replace('.','_')+'_'+k+'.'+ext);p.write_bytes(raw);j[k]={'path':str(p.name),'len':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
      except Exception:j[k]=str(v)[:300]
     else:j[k]=v
    results.append(j)
   except Exception as e:results.append({'error':str(e)});break
 base.with_suffix('.json').write_text(json.dumps(results,indent=2))
def main():
 seen=set()
 while True:
  try:ports=json.loads((BASE/'ports.json').read_text())
  except:time.sleep(.2);continue
  for tag in ['JP','K']:
   if not ports.get(tag) or not isinstance(ports[tag],list):continue
   f=BASE/tag/'request.json'
   if tag not in seen:
    try:
     probe(tag,ports[tag][0],[{'event':'gpu.stats.get'},{'event':'memory.read','address':0x04000000,'size':16},{'event':'gpu.buffer.renderColor','type':'base64'}],BASE/tag/'probe')
     seen.add(tag)
    except Exception as e:print('probe failed',tag,str(e),flush=True)
   if f.exists():
    try:
     r=json.loads(f.read_text());f.unlink()
     probe(tag,ports[tag][0],r['requests'],BASE/tag/r['tag'])
    except Exception as e:print('request error',tag,str(e),flush=True)
  time.sleep(.12)
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Standalone decoder cadence QA. libavcodec 61 parser/decoder + scheduling logic from
PPSSPP 2.0.2 AvcDecoder.cpp; not a PSP firmware or game execution test."""
from fix_dpb import *
import ctypes as C, collections, concurrent.futures
lib=C.CDLL('libavcodec.so.61');u=C.CDLL('libavutil.so.59')
p=C.c_void_p;i=C.c_int;l=C.c_int64
class Parser(C.Structure):
 _fields_=[('priv',p),('parser',p),('frame_offset',l),('cur_offset',l),('next_frame_offset',l),('pict_type',i),('repeat_pict',i),('pts',l),('dts',l),('last_pts',l),('last_dts',l),('fetch_timestamp',i),('cur_frame_start_index',i),('cur_frame_offset',l*4),('cur_frame_pts',l*4),('cur_frame_dts',l*4),('flags',i),('offset',l),('cur_frame_end',l*4),('key_frame',i),('dts_sync_point',i),('dts_ref_dts_delta',i),('pts_dts_delta',i)]
class Packet(C.Structure):
 _fields_=[('buf',p),('pts',l),('dts',l),('data',p),('size',i)]
class Frame(C.Structure):
 _fields_=[('data',p*8),('linesize',i*8),('extended_data',p),('width',i),('height',i),('nb_samples',i),('format',i),('key_frame',i),('pict_type',i),('sar',i*2),('pts',l)]
def fn(lib,name,result,args):
 x=getattr(lib,name);x.restype=result;x.argtypes=args;return x
find=fn(lib,'avcodec_find_decoder_by_name',p,[C.c_char_p])
alloc=fn(lib,'avcodec_alloc_context3',p,[p]);op=fn(lib,'avcodec_open2',i,[p,p,p])
parser=fn(lib,'av_parser_init',C.POINTER(Parser),[i]);parse2=fn(lib,'av_parser_parse2',i,[C.POINTER(Parser),p,C.POINTER(p),C.POINTER(i),p,i,l,l,l])
pktalloc=fn(lib,'av_packet_alloc',C.POINTER(Packet),[]);pktnew=fn(lib,'av_new_packet',i,[C.POINTER(Packet),i])
pktunref=fn(lib,'av_packet_unref',None,[C.POINTER(Packet)])
send=fn(lib,'avcodec_send_packet',i,[p,C.POINTER(Packet)]);receive=fn(lib,'avcodec_receive_frame',i,[p,C.POINTER(Frame)])
framealloc=fn(u,'av_frame_alloc',C.POINTER(Frame),[]);frameunref=fn(u,'av_frame_unref',None,[C.POINTER(Frame)])
setopt=fn(u,'av_opt_set_int',i,[p,C.c_char_p,l,i]);setlog=fn(u,'av_log_set_level',None,[i]);setlog(16)
NOPTS=-(1<<63);UNUSED=-(1<<31)
def run(name,blob):
 ss=split(blob);gs,n=getgroups(ss);codec=find(b'h264');ctx=alloc(codec);assert setopt(ctx,b'threads',1,0)==0;assert op(ctx,codec,None)==0
 pc=alloc(None);pr=parser(27);pr.contents.flags|=1;pk=pktalloc();fr=framealloc()
 first=True;bt=0;last=0;step=2;released=0;queue=collections.deque();ticks={};hist=collections.Counter();multi=[]
 def get():
  while receive(ctx,fr)>=0:
   v=fr.contents.pts;assert 0<=v<n,(name,v);queue.append(v);frameunref(fr)
 ix=0
 for g in gs:
  for a in frames(ss,g):
   buf=C.create_string_buffer(a+bytes(64));out=p();sz=i();used=parse2(pr,pc,C.byref(out),C.byref(sz),buf,len(a),NOPTS,NOPTS,0);assert used==len(a)
   t=pr.contents;c=t.dts_ref_dts_delta;d=t.pts_dts_delta;timed=c!=UNUSED and d!=UNUSED
   if timed:
    if t.dts_sync_point>0:
     if first:bt=0
     elif c>0:bt+=c
     else:bt=last+step
     rt=bt
    else:rt=bt+c
    if not first and rt>last:step=rt-last
    last=rt;first=False;ticks[ix]=rt+d
   assert pktnew(pk,len(a))==0;C.memmove(pk.contents.data,a,len(a));pk.contents.pts=ix;pk.contents.dts=NOPTS
   assert send(ctx,pk)==0;get();pktunref(pk)
   qty=0
   while queue and ((timed and ticks.get(queue[0],-1)<=rt) or (not timed and ix+1-released>3)):
    v=queue.popleft();ticks.pop(v,None);released+=1;qty+=1
   hist[qty]+=1
   if qty>1:multi.append([ix,qty])
   ix+=1
 assert ix==n;assert send(ctx,None)==0;get();drain=len(queue);released+=drain;assert released==n
 r={'frames':n,'decode_output_histogram':dict(hist),'multi_picture_calls':multi,'drain_frames':drain,'all_frames_released':True}
 print(name,'frames',n,'hist',hist,'multi',multi[:10],'drain',drain,flush=True);return r
def main():
 report={}
 with (W/'A09AU.iso').open('rb') as f,(W/'A09AX.iso').open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as a,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as b:
  fs=iso_files(a)
  p,n=fs['/PSP_GAME/USRDIR/MOV02.PMF'];report['A09AU_MOV02_control']=run('A09AU_MOV02',a[p:p+n])
  for x in sorted(k for k in fs if k.endswith('.PMF') and 'MOV00' not in k and 'ICON1' not in k):
   p,n=fs[x];report[x]=run(x,b[p:p+n]);(P/'A09AX_DECODER_CADENCE_QA.json').write_text(json.dumps(report,indent=2)+'\n')
   assert not report[x]['multi_picture_calls'] and report[x]['drain_frames']==1
  assert report['A09AU_MOV02_control']['multi_picture_calls'][0]==[356,2]
if __name__=='__main__':main()

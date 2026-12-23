"""Read-only QA of the two user-supplied PPSSPP v2.0.1 states for ULJS00183.
No state or game data is redistributed. Run locally with own state/ISO files.
"""
from pathlib import Path
import struct,hashlib,zstandard,mmap,re,json,sys
from probe import Virtual
sha=lambda b:hashlib.sha256(b).hexdigest()
def analyze(p,iso):
 b=p.read_bytes();rev,compress,packed,rawsize=struct.unpack_from('<4I',b);assert rev==5 and compress==2 and len(b)-packed==176
 raw=zstandard.ZstdDecompressor().decompress(b[176:],max_output_size=rawsize);assert len(raw)==rawsize and raw[:16].rstrip(b'\0')==b'SaveStart' and raw[20:29]==b'ULJS00183';assert raw[0x40:0x46]==b'Memory'
 title_off=0xc56d75;assert raw[title_off-21:title_off-16]==b'Adell';title=raw[title_off:title_off+19];adj=raw[title_off+19];assert title==b'Cazador de demonios' and adj==3
 # SaveStart v6/Memory v3: serialized RAM base +0x60 for these two exact states.
 f=[]
 for i in range(3):
  a=0x09f65000+i*256-0x08000000+0x60+128;u=struct.unpack_from('<5i4B2H7i4I',raw,a)
  f.append({'id':i,'decode_pos':u[0],'end_sample':u[1],'status':u[6],'channels':u[8],'frame_bytes':u[9],'file_size':u[13],'file_offset':u[12],'loop':u[14],'stream_bytes':u[15],'buffer':u[18],'buffer_size':u[20]})
 stream=f[2];assert stream['status']==6 and stream['frame_bytes']==280 and stream['loop']==-1
 with iso.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
  class D:
   def read(self,o,n):return m[o:o+n]
  bo,bn=Virtual.tree(D())['/PSP_GAME/USRDIR/SOUND_01_JP.DAT'];o=bo;matches=[]
  while (o:=m.find(b'RIFF',o,bo+bn))!=-1:
   n=struct.unpack_from('<I',m,o+4)[0]+8
   if n==stream['file_size'] and m[o+8:o+12]==b'WAVE':matches.append(o)
   o+=4
  assert len(matches)==1;song=m[matches[0]:matches[0]+stream['file_size']]
  a=stream['buffer']-0x08000000+0x60;ring=raw[a:a+stream['buffer_size']];cur=stream['file_offset'];valid=range(cur,min(cur+stream['stream_bytes'],len(ring))-279,280);bad=sum(ring[i:i+280]!=song[i:i+280] for i in valid)
 channels=[]
 for i,m in enumerate(re.finditer(b'AudioChannel'.ljust(16,b'\0'),raw)):
  a=m.start();assert struct.unpack_from('<I',raw,a+16)[0]==4;x=struct.unpack_from('<?10I',raw,a+20);channels.append({'channel':i,'reserved':x[0],'queued_address':hex(x[1]),'sample_count':x[2],'volume_left':x[3],'volume_right':x[4],'remaining_samples':x[6],'waiting_thread':x[7]})
 return {'state_sha256':sha(b),'raw_state_sha256':sha(raw),'emulator_version':b[16:48].split(b'\0')[0].decode(),'old_title_field_addr':'0x08c56d15','title_field_len':len(title),'adjacent_internal_byte':adj,'title_not_null_terminated_in_field':True,'atrac':f,'bank_track_offset':matches[0]-bo,'queued_frames_compared':len(valid),'queued_frames_mismatched':bad,'psp_audio_channels':channels}
if __name__=='__main__':print(json.dumps({Path(p).name:analyze(Path(p),Path(sys.argv[1])) for p in sys.argv[2:]},indent=2))

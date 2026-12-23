"""A09T read-only audit: original ELF from locally decrypted EBOOT and candidate ELF.
Re-run with user-owned source. No original audio or binaries required in repo.
"""
import sys,re,collections,hashlib,json,struct
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'a09q_work'))
from probe import Virtual,dec,start,nis
import mmap
def sha(b):return hashlib.sha256(b).hexdigest()
original=next((H/'original').rglob('*EBOOT.BIN')).read_bytes()
with (H/'A09T.iso').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
 class D:
  def read(self,o,n):return m[o:o+n]
 tree=Virtual.tree(D());a,n=tree['/PSP_GAME/SYSDIR/EBOOT.BIN'];patched=m[a:a+n]
assert sha(original)=='630631c2df14612c6e005920c128e655894f6f08787ab2a58f022775d6c47a77'
# Confirm direct native calls to PSP ATRAC and sound engine match original.
ranges={
 'sas_audio_low_level':(0x8815000,0x881a000),
 'atrac_play_thread_and_channel_control':(0x8824000,0x8829000),
 'mpeg_audio_video':(0x8847000,0x8849000),
 'playback_request':(0x88276a4,0x88278f8),
 'fade_and_track_control':(0x88278f8,0x8827b00),
 'stop_music':(0x8827b9c,0x8827bd0),
 'other_audio_control':(0x8827d40,0x8827f10),
 'high_level_music_wrappers':(0x8948c04,0x8949000),
 'script_audio_dispatch':(0x8888100,0x8888700),
}
def readcode(e,a,z):return e[a-0x8804000+0x54:z-0x8804000+0x54]
out={}
for k,(a,z) in ranges.items():
 x,y=readcode(original,a,z),readcode(patched,a,z)
 out[k]={'start':hex(a),'end':hex(z),'bytes':len(x),'same':x==y,'sha256':sha(x)}
 assert x==y
def members(path):
 with path.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  class D:
   def read(self,o,n):return m[o:o+n]
  t=Virtual.tree(D());read=lambda k:m[t[k][0]:sum(t[k])]
  p=dict(nis(read('/PSP_GAME/USRDIR/SCRIPTPACK.DAT')))
  s=dict(start(dec(read('/PSP_GAME/USRDIR/START_JP.LZS'))))
  scripts={k:sha(b) for k,b in {**s,**p}.items() if k.startswith('script')}
  music=s['music.dat'];bank={n:sha(read('/PSP_GAME/USRDIR/'+n)) for n in ['SOUND_01_JP.DAT','SOUND_02_JP.DAT']}
  fields=[music[8+i*104:8+i*104+16]+music[8+i*104+96:8+(i+1)*104] for i in range(86)]
  return scripts,bank,fields
old,obank,ofields=members(H.parent/'a09q_work/source.iso')
new,nbank,nfields=members(H/'A09T.iso')
assert old==new and obank==nbank and ofields==nfields
log=(H/'test2/stdout').read_text()
decode=collections.Counter(re.findall(r'sceAtracDecodeData\((\d+),',log))
starts=collections.Counter(re.findall(r'sceAtracSetHalfwayBuffer\((\d+),',log))
releases=collections.Counter(re.findall(r'sceAtracReleaseAtracID\((\d+)\)',log))
assert decode=={'2':1846} and starts=={'2':3}
report={
 'original_elf_sha256':sha(original),'ranges':out,
 'script_members_unchanged':len(old),'music_records_numeric_fields_unchanged':len(ofields),
 'audio_banks_unchanged':obank==nbank,
 'runtime':{'emulator':'PPSSPP 1.20.4 SDL','test_target_sha256':'fe14682339519ed4cb57d8654f04cb5b32c7d25cd18b729d75aeb3636816a44c','final_target_sha256':'f7857608ce2509318d04c2f4c3bc265870ec5633b8f34ac70e1eece15e03e8d5','final_boot_only':True,'scope':'title, normal save load, village and status menu; DLC disabled by game warning, no battle transition','save_level':3162,'decodes_by_atrac_id':dict(decode),'start_buffer_by_atrac_id':dict(starts),'release_by_atrac_id':dict(releases),'log_sha256':sha(log.encode()),'loaded_adell_class_different_from_reported':True},
 'audio_fixed':False,'battle_double_music_reproduced':False,
 'recommendation':'Trace controller 0x088276a4 and stop 0x08827b9c with both song IDs and timestamp or equivalent HLE trace at exact battle boundary; do not assume repeated initialization of one decoder means simultaneous music.'
}
(H/'QA_AUDIO_CODE.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report['runtime']))

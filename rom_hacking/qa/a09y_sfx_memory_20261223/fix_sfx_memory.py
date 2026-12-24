"""Repair stale boot heap bound in the supplied A09X executable.

Compute the actual highest PT_LOAD end, so the original allocator's
page rounding preserves the original kernel/thread reservation.
No changes to sound assets, SAS code, thread stack size, text or graphics.
"""
import hashlib,struct
BASE="6af48384317e234d116571fb3952cea7c13ffe0974583a457a9930723ada0a58"
def sha(d):return hashlib.sha256(d).hexdigest()
def build(base):
    if sha(base)!=BASE:raise ValueError("Expected intact A09X EBOOT")
    assert base[:6]==b'\x7fELF\x01\x01'
    phoff=struct.unpack_from('<I',base,28)[0]
    entsize,num=struct.unpack_from('<HH',base,42)
    segs=[struct.unpack_from('<8I',base,phoff+i*entsize) for i in range(num)]
    loads=[s for s in segs if s[0]==1]
    end=max(s[2]+s[5] for s in loads)
    p=0x08814008
    seg=next(s for s in loads if s[2]<=p and p+8<=s[2]+s[4])
    off=seg[1]+p-seg[2]
    before=struct.unpack_from('<II',base,off)
    assert before==(0x3c0208d4,0x2442f800)
    old_end=0x08d3f800
    assert end==0x08d4aebc
    after=(0x3c020000|((end+0x8000)>>16),0x24420000|(end&0xffff))
    out=bytearray(base);struct.pack_into('<II',out,off,*after)
    aligned=lambda x:(x+0xfff)&~0xfff
    reclaimed=aligned(end)-aligned(old_end)
    assert reclaimed==0xb000
    return bytes(out),{"base_elf_sha256":sha(base),"target_elf_sha256":sha(out),
        "boot_heap_address":hex(p),"file_offset":hex(off),"old_instructions":[hex(x) for x in before],"new_instructions":[hex(x) for x in after],
        "old_program_end":hex(old_end),"actual_program_end":hex(end),
        "old_aligned_bound":hex(aligned(old_end)),"new_aligned_bound":hex(aligned(end)),
        "restored_thread_reservation_bytes":reclaimed,"old_fixed_pool_bytes":0x1203000,"new_fixed_pool_bytes":0x1203000-reclaimed}

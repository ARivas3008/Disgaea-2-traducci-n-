"""Associate read-only PPSSPP ISO reads with file extents from transition_audit.py."""
import argparse,collections,json
from pathlib import Path
def run(root,inventory,label):
    data=inventory[label]['files'];fs=sorted((v['offset'],v['offset']+v['bytes'],k) for k,v in data.items())
    counter=collections.Counter(); groups=[];short=[];outside=[];reads=0
    for ln in (root/label/'io.tsv').read_text().splitlines():
        row=ln.split('\t')
        if len(row)!=5:continue
        frame,method,o,n,actual=row;frame,o,n,actual=map(int,(frame,o,n,actual));reads+=1
        k=next((k for p,z,k in fs if p<=o<z),None)
        if actual!=n:short.append([frame,method,o,n,actual])
        if k is None:
            counter['[metadata/padding]']+=1;continue
        counter[k]+=1
        p,z,_=next(v for v in fs if v[2]==k)
        aligned_end=(z+2047)//2048*2048
        if o+actual>aligned_end:outside.append([frame,k,o,n,actual,aligned_end])
        if groups and groups[-1]['file']==k:
            groups[-1]['last_frame']=frame;groups[-1]['reads']+=1;groups[-1]['bytes']+=actual
        else:groups.append({'file':k,'first_frame':frame,'last_frame':frame,'reads':1,'bytes':actual})
    return {'reads':reads,'distinct_files':len([k for k in counter if not k.startswith('[')]),'metadata_reads':counter.get('[metadata/padding]',0),'file_switches':max(0,len(groups)-1),'short_reads':short,'outside_sector_padding':outside,'groups':groups}
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('inventory',type=Path);ap.add_argument('root',type=Path);ap.add_argument('output',type=Path);a=ap.parse_args()
    d=json.loads(a.inventory.read_text());r={k:run(a.root,d,k) for k in ['A09H','JP']};a.output.write_text(json.dumps(r,indent=2))
    for k,v in r.items():print(k,{a:b for a,b in v.items() if a!='groups'})

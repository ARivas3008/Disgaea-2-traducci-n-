"""Map existing access units to fixed PES timestamp anchors without modifying picture NALs."""
def adaptive_segments(ff,orig_sizes,seg,max_drift=12):
 n=len(ff);orig=[a for a,b in seg]+[n];budgets=[sum(orig_sizes[a:b]) for a,b in seg];p=[0]
 for x in ff:p.append(p[-1]+len(x))
 states={0:(0,[0])}
 for j,budget in enumerate(budgets):
  end0=orig[j+1];ends=[n] if j==len(budgets)-1 else range(max(j+1,end0-max_drift),min(n-(len(budgets)-j-1),end0+max_drift)+1);new={}
  for b in ends:
   best=None
   for a,(cost,path) in states.items():
    if b<=a:continue
    pad=budget-(p[b]-p[a]);
    if pad<0 or 0<pad<6:continue
    q=cost+(b-end0)**2
    if best is None or q<best[0]:best=(q,path+[b])
   if best:new[b]=best
  states=new
  if not states:return None
 if n not in states:return None
 cuts=states[n][1];return list(zip(cuts,cuts[1:])),budgets

def filler(n):assert n>=6;return b'\0\0\0\1\x0c'+b'\xff'*(n-6)+b'\x80'
def adaptive_fill(ff,orig_sizes,seg,max_drift=12):
 match=adaptive_segments(ff,orig_sizes,seg,max_drift)
 if match is None:return None
 newseg,budgets=match;out=list(ff);pads=[0]*len(ff)
 for (a,b),(o,p),budget in zip(newseg,seg,budgets):
  extra=budget-sum(map(len,ff[a:b]));assert extra==0 or extra>=6
  # Assign filler in the same segment, targeting the native AU budgets resampled to new AU count.
  native=orig_sizes[o:p];weights=[sum(native[(i-a)*len(native)//(b-a):(i-a+1)*len(native)//(b-a)]) for i in range(a,b)]
  for i in sorted(range(a,b),key=lambda i:weights[i-a]-len(ff[i]),reverse=True):
   m=min(extra,max(0,weights[i-a]-len(ff[i])))
   if m>=6:pads[i]+=m;extra-=m
   if extra<6:break
  if extra:
   i=max(range(a,b),key=lambda i:pads[i]);assert pads[i] or extra>=6;pads[i]+=extra
  for i in range(a,b):
   if pads[i]:out[i]+=filler(pads[i])
  assert sum(map(len,out[a:b]))==budget
 return out,pads,newseg

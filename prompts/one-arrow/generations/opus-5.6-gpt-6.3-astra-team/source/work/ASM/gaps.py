import re,sys
L=open(sys.argv[1],errors='replace').read().splitlines()
def ts(l): m=re.match(r'(\d+):(\d+)\.(\d+)',l); return int(m[1])*60+int(m[2])+int(m[3])/1000 if m else None
st=[i for i,l in enumerate(L) if 'STILL' in l]
if len(st)>1: L=L[st[0]:st[1]+1]          # second frame = warm
rows=[(ts(l),l) for l in L if ts(l) is not None]; print('warm frame', round(rows[-1][0]-rows[0][0],2),'s')
import collections; ph=collections.OrderedDict()
def key(l):
    l=l.split('|',1)[1].strip(); l=re.sub(r'Fra: \d+ \| Mem: [\dMG.]+ \| ','',l); l=re.sub(r'[\d,./]+','#',l); return ' '.join(l.split()[:4])
for a,b in zip(rows,rows[1:]): k=key(a[1]); ph[k]=ph.get(k,0)+b[0]-a[0]
for k,v in sorted(ph.items(),key=lambda x:-x[1])[:14]: print(f'{v:6.2f} s  {k}')

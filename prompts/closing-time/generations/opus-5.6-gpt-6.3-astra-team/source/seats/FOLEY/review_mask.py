"""Read point comparisons from mask.py without rebuilding the scene."""
import csv,sys
from pathlib import Path
from collections import defaultdict
frame=defaultdict(list)
with (Path(__file__).resolve().parent/'checks'/'mask_v4b.csv').open(encoding='utf-8-sig') as fp:
    for r in csv.DictReader(fp):
        key=r['file'] if not r['id'].startswith('STEM_') else r['id']
        frame[int(r['frame'])].append((float(r['broad']),float(r['presence']),key))
for word in sys.argv[1:]:
    f=int(word)
    z=sorted(frame[f],reverse=True)
    a=[r for r in z if r[2].startswith('STEM_')][:3]
    b=[r for r in z if not r[2].startswith('STEM_')][:6]
    print(f,' '.join('%s %+.1f/%+.1f'%(k.removeprefix('STEM_'),x,y) for x,y,k in a),'||',' '.join('%s %+.1f/%+.1f'%(k,x,y) for x,y,k in b))

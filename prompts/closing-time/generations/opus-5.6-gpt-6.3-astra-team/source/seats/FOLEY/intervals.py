"""Integrate disjoint 83.33 ms energy windows for a given shot / cue."""
from pathlib import Path
import csv,sys,numpy as np
here=Path(__file__).resolve().parent
ears='--ears' in sys.argv
if ears:sys.argv.remove('--ears')
version='v4b'
if '--version' in sys.argv:
    i=sys.argv.index('--version');version=sys.argv[i+1];del sys.argv[i:i+2]
with (here/'checks'/(('mask_by_ear_' if ears else 'mask_')+version+'.csv')).open(encoding='utf-8-sig') as f:data=list(csv.DictReader(f))
def m(rows,band):
    a=np.array([float(x[band+'_level']) for x in rows])
    b=np.array([float(x[band]) for x in rows])
    return round(10*np.log10(np.mean(10**(a/10))),1),round(10*np.log10(np.sum(10**(a/10))/np.sum(10**((a-b)/10))),1)
for arg in sys.argv[1:]:
    a,b,keys=arg.split(':')
    summary=[]
    for key in keys.split(','):
        rows=[r for r in data if r['id']==key or r['file']==key]
        rows=[r for r in rows if int(r['frame']) in range(int(a)+1,int(b)+1,2)]
        if rows and ears:
            print(key, a,b, 'K / L R M and 2-6k / L R M relative dB:', ' '.join('%+.1f'%m(rows,bnd+p)[1] for bnd in ('broad','presence') for p in ('','_left','_right','_mono')))
        elif rows:summary.append((key,len(rows),*m(rows,'broad'),*m(rows,'presence')))
    if not ears:print(a,b,' '.join('%s[%d] %.1f/%+.1f kHz %.1f/%+.1f'%r for r in summary))

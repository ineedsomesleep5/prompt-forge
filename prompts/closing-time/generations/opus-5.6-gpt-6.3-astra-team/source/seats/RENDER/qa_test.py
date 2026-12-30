"""Negative tests for missing frames, invalid sizes, corruption, blackouts and cue-aware flashes."""
from pathlib import Path
import sys,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
from watch import FrameWatch
spec='1-8,96-98';args=argparse.Namespace(source='bench/faults/in',out='bench/faults/out',frames=spec,report=None,
    width=160,height=90,mode='display',ext='png',grain=0,compression=1)
w=FrameWatch(args)
def put(f,val,dim=(90,160,3)):png(framefile(w.src,f),np.full(dim,val,dtype='uint8'))
for f in [1,2,3,4,5,6,7,8,96,97,98]:
    if f==3:write(framefile(w.src,f),b'not an image')
    elif f==5:put(f,20,(45,80,3))
    elif f==8:
        p=framefile(w.src,f)
        if p.exists():p.unlink()
    else:put(f,{2:0,6:170,97:190,98:180}.get(f,40))
w.check();r=w.report()
assert set(r['errors'])=={2,3,5} and r['missing']=='2-3,5,8',r
assert 97 not in r['unexpected_jumps'] and 7 in r['unexpected_jumps'],r
assert r['rows'][97]['cue']
for f in [2,3,5,8,6]:put(f,40+f%3)
w.check();r=w.report()
assert not r['missing'] and not r['errors'] and not r['unexpected_jumps'],r
rows={f:{'up':f%2,'down':1-f%2} for f in range(1,11)}
assert flashes(rows)['0.75']['max_pairs_in_one_second']==5
print('Passed invalid images, absent frame, black, size, recovery, event-matching and five full-frame flashes')

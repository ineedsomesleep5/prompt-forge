"""Estimate instance sync by visible moving count, before occupying a GPU turn."""
from pathlib import Path
import sys,time
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D.parent/'o2'),str(D.parent/'o1'),str(D.parents[1]/'common')]
import numpy as np, motion, camera, freefall_common as ff
import still
from types import SimpleNamespace
motion._open()
T=motion.T
half=np.array([np.linalg.norm(k["half"]) for k in T["kinds"]])[T["kind"]]
S=motion.shard_info()
P=still.wrap(motion.state,'rows',lambda n:half)
Q=still.wrap(motion.shards,'shards',lambda n:np.full(n,.012))
def measure(fs,px=1):
    still.PX=px
    for f in fs:
        still._x[0]=f
        P(float(ff.phys(f)),float(ff.phys(f)))
        if f>=447 and S: Q(float(ff.phys(f)),float(ff.phys(f)))
        a=still.stats['rows'][0];b=still.stats['shards'][0] if f>=447 and S else 0
        print(px,f,a,b,round((a+b)*.000072,2),flush=True)
if __name__=='__main__':
    for px in [1.0,1.75,2.75]:
        try:measure([467,478,484,490,496,504,511,523,535,570,621,623,625,630,640,650],px)
        except Exception as e:print(e)


import sys,time; sys.path.insert(0,'core'); from common import *
N=["cut1","guard1","kick1","thrust1","kneel1","grap1","parry1"]; reset(); T=[]
for n in N: t=time.process_time(); append_collection(f"publish/F_{n}.blend",f"F_{n}",link=True); T.append(round(time.process_time()-t,2))
print('LNK',T,flush=True)
# strip variant: collections in one file with shared materials

"""python work/LOOK/flick.py dir step : graded pictures: whole-picture and 16x9-block second differences per section, worst frames, section borders"""
import sys,cv2,numpy as np,glob,re
from concurrent.futures import ThreadPoolExecutor
d,st=sys.argv[1],int(sys.argv[2]); F={int(re.findall(r"\d+",p)[-1]):p for p in glob.glob(d+"/*.png")}; fr=sorted(F)
def rd(f): i=cv2.imread(F[f]); return cv2.resize(i,(32,18),interpolation=cv2.INTER_AREA).astype(np.float32)@np.float32([.11,.59,.30]), i.reshape(-1,3).mean(0)
with ThreadPoolExecutor(8) as P: R=list(P.map(rd,fr))
B={f:r[0] for f,r in zip(fr,R)}; M={f:r[1] for f,r in zip(fr,R)}
SEC=dict(R01=(1,120),R02=(115,234),R03=(229,327),R04=(322,413),R05=(408,486),R06=(481,557),R07=(552,628),R08=(623,700),R09=(695,762),R10=(757,814),R11=(809,846)); E={}
for f in fr:
    if f-st in B and f+st in B:
        k=B[f]-(B[f-st]+B[f+st])/2; m=M[f]-(M[f-st]+M[f+st])/2; E[f]=(float(np.abs(m).max()),float(np.sqrt((k*k).mean())),float(np.abs(k).max()),np.unravel_index(np.abs(k).argmax(),k.shape))
for s,(a,b) in SEC.items():
    q=[f for f in E if a<=f<=b]
    if len(q)<5: print(s,"-"); continue
    g=np.array([E[f][:3] for f in q]); w=sorted(q,key=lambda f:-E[f][1]/np.median(g[:,1]))[:5]
    print(f"{s} whole {np.median(g[:,0]):.2f} blocks {np.median(g[:,1]):.2f} | worst: "+"  ".join(f"f{f} whole {E[f][0]:.1f} blk {E[f][1]:.1f} max {E[f][2]:.0f}@{E[f][3][1]/32:.2f},{E[f][3][0]/18:.2f}" for f in w))
print("borders:", {f"{a}": [(f,round(E[f][0],2),round(E[f][1],2)) for f in E if a-4<=f<=a+8] for a in (117,232,325,411,484,555,626,698,760,812)})

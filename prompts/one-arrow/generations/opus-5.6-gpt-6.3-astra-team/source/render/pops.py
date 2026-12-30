"""pops.py DIR [step] : motion check on graded frames (ASM). For every frame: how unlike the middle of its two neighbours it is (blocks), and its brightness against the neighbours. Prints the outliers and the values at the section borders."""
import sys,os,re,json,glob,cv2,numpy as np; from concurrent.futures import ThreadPoolExecutor
d=sys.argv[1]; SEC=json.load(open('core/sections.json')); P={int(re.search(r'(\d{4})\.png$',p)[1]):p for p in glob.glob(d+'/F_*.png')+glob.glob(d+'/[0-9]*.png')}; F=sorted(P); st=min(b-a for a,b in zip(F,F[1:]))
rd=lambda f: cv2.resize(cv2.imread(P[f]).astype(np.float32),(64,36),interpolation=cv2.INTER_AREA)
with ThreadPoolExecutor(8) as ex: I=dict(zip(F,ex.map(rd,F)))
R={}; B={f:float(I[f].mean()) for f in F}
for f in F:
    if f-st in I and f+st in I: a,b,c=I[f-st],I[f],I[f+st]; R[f]=(float(np.abs(b-.5*(a+c)).mean()),float(np.abs(c-a).mean()/2),B[f]-.5*(B[f-st]+B[f+st]))
def loc(f,k): v=sorted(R[g][k] for g in R if abs(g-f)<=12*st); return v[len(v)//2]
O=sorted(((R[f][0]/(loc(f,0)+.4),f) for f in R),reverse=True)[:14]
print('frames',len(F),'step',st,'| missing',[f for f in range(F[0],F[-1]+1,st) if f not in P][:20]); print('POPS (x times the local unrest):',[(f,round(r,1),f'{R[f][0]:.1f}') for r,f in O if r>2])
print('BRIGHTNESS jumps:',[(f,round(R[f][2],2)) for f in sorted(R,key=lambda f:-abs(R[f][2]))[:12] if abs(R[f][2])>.8])
print('SECTION BORDERS:',[(s,f,f'{R[f][0]/(loc(f,0)+.4):.1f}x') for s,(a,b) in list(SEC.items())[1:] for f in [min(R,key=lambda g:abs(g-a-6))]])

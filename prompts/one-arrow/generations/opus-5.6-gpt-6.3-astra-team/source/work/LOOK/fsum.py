"""fsum.py : joins tmp/LOOK/fc_*.npz and judges the film"""
import numpy as np,glob
F=[];V=[];L=[]
for p in glob.glob("tmp/LOOK/fc_*.npz"): z=np.load(p); F+=list(z["f"]); V+=list(z["v"]); L+=list(z["low"])
o=np.argsort(F); _,u=np.unique(np.array(F)[o],return_index=True); o=o[u]; F=np.array(F)[o]; V=np.array(V)[o]; L=np.array(L)[o]; D={f:i for i,f in enumerate(F)}
print("files",len(F),"of 846, missing",[f for f in range(1,847) if f not in D][:80],"sizes",np.unique(V[:,:3],axis=0).tolist())
m=V[:,3:6].mean(1); print("mean min/max",m.min().round(1),F[m.argmin()],m.max().round(1),F[m.argmax()]); r=V[:,5]/V[:,4]; g=V[:,3]/V[:,4]; print("pink test (R and B both over G) max",round(float(np.minimum(r,g).max()),2),"f",F[np.minimum(r,g).argmax()],"| magenta area max %.2f %% f%d"%(V[:,11].max(),F[V[:,11].argmax()]))
for n,c in (("one channel full",6),("white-out",7),("black <=3",8),("black <=9",9)): k=np.argsort(-V[:,c])[:7]; print(f"{n:17s}",[(int(F[i]),round(float(V[i,c]),2)) for i in k])
SEC=dict(R01=(1,120),R02=(115,234),R03=(229,327),R04=(322,413),R05=(408,486),R06=(481,557),R07=(552,628),R08=(623,700),R09=(695,762),R10=(757,814),R11=(809,846))
S=[];
for f in F:
    if f-1 in D:
        a,b=D[f-1],D[f]; S.append((f,m[b]-m[a],float(np.median(np.abs(L[b]-L[a])))))
S=np.array(S); print("biggest level steps:",[(int(s[0]),round(s[1],1)) for s in S[np.argsort(-np.abs(S[:,1]))][:24]])
W=[]                                     # one odd frame: differs from both neighbours in the same direction
for f in F:
    if f-1 in D and f+1 in D: a,b,c=L[D[f-1]],L[D[f]],L[D[f+1]]; k=b-(a+c)/2; W.append((f,m[D[f]]-(m[D[f-1]]+m[D[f+1]])/2,float(np.median(np.abs(k))),float(np.median(k))))
W=np.array(W); print("single odd frames (whole picture):",[(int(w[0]),round(w[1],2),round(w[3],2)) for w in W[np.argsort(-np.abs(W[:,1]))][:14]])
for s,(a,b) in SEC.items():
    q=[(int(w[0]),round(w[1],2)) for w in W if a-2<=w[0]<=a+9]; print(s,"border",a,"largest odd",max(q,key=lambda t:abs(t[1])) if q else "-", end=" | ")
print(); G=V[:,10]; print("grain sigma per 60 frames:",[(int(a),round(float(np.median(G[(F>=a)&(F<a+60)])),2)) for a in range(1,847,60) if ((F>=a)&(F<a+60)).any()])

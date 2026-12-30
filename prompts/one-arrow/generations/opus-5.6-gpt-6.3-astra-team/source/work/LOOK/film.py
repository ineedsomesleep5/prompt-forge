"""python work/LOOK/film.py film.mp4 sheet.png : steps in brightness that break the local trend, frozen or doubled frames, contact sheet of 24 frames"""
import sys, cv2, numpy as np
c=cv2.VideoCapture(sys.argv[1]); n=int(c.get(7)); V=[]; T=[]; D=[]; p=None; i=0
while True:
    ok,a=c.read()
    if not ok: break
    i+=1; s=cv2.resize(a,(160,90),interpolation=cv2.INTER_AREA).astype(np.float32); V.append(s.reshape(-1,3).mean(0)); D.append(0 if p is None else float(np.abs(s-p).mean())); p=s
    if (i-1)%36==0: T.append(cv2.putText(cv2.resize(a,(480,270),interpolation=cv2.INTER_AREA),str(i),(8,262),0,.6,(255,255,255),1,cv2.LINE_AA))
V=np.array(V); E=np.abs(V[1:-1]-(V[:-2]+V[2:])/2).max(1); k=np.argsort(-E)[:14]; print("frames",i,"fps",c.get(5),"size",int(c.get(3)),int(c.get(4)),"typical step",round(float(np.median(E)),2)); print("largest steps:",sorted((int(q)+2,round(float(E[q]),1)) for q in k))
D=np.array(D); print("frozen frames:",[j+1 for j in range(1,len(D)) if D[j]<.05][:40])
while len(T)%4: T.append(np.zeros_like(T[0]))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(T[q:q+4]) for q in range(0,len(T),4)]))

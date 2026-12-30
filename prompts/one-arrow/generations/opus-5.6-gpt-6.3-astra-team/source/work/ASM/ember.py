import cv2, numpy as np
R=[]
def find(i):
    b,g,r=[i[...,k].astype(int) for k in range(3)]; h,w=r.shape; m=((r>235)&(b<140)&(g>120)).astype('u1'); m[:, :int(w*.18)]=0; m[:int(h*.35)]=0; n,l,s,c=cv2.connectedComponentsWithStats(m); 
    return None if n<2 else c[1+s[1:,4].argmax()]
for s,f in (("R10",790),("R10",794),("R10",798),("R10",802),("R10",806),("R10",812),("R11",816),("R11",822)):
    i=cv2.imread(f"tmp/clip/{s}/F_{f:04d}.png")
    if i is None: i=np.zeros((1080,1920,3),'u1')
    c=find(i); c=c if c is not None else (960,540); x=int(np.clip(c[0]-60,0,1800)); y=int(np.clip(c[1]-45,0,990)); z=cv2.resize(i[y:y+90,x:x+120],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); cv2.putText(z,f"{f} {x},{y}",(6,20),0,.6,(255,255,255),1); R.append(z)
cv2.imwrite("stills/ASM/ember.png",np.vstack([np.hstack(R[:4]),np.hstack(R[4:])]))

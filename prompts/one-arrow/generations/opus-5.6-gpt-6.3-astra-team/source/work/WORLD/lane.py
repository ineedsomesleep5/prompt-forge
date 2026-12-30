"""lane.py x0 x1 out.jpg: hill shade, mud, snow, wat, comp of the near map, |y|<2.6"""
import sys, numpy as np, cv2
a,b=float(sys.argv[1]),float(sys.argv[2]); d=np.load("tmp/WORLD/near.npz"); r=.01; s=np.s_[int((a+9)/r):int((b+9)/r), int((9-2.6)/r):int((9+2.6)/r)]
Z=d["z"][s].astype(np.float32); gx,gy=np.gradient(Z,r); n=np.stack([-gx,-gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); L=np.array([.75,-.35,.32]); L/=np.linalg.norm(L)
R=[np.clip((n@L)*1.5,0,1)*255]+[d[k][s].astype(np.float32) for k in ("mud","snow","wat","comp")]
o=[]
for k,i in zip(("hill","mud","snow","wat","comp"),R): i=np.flipud(i.T).astype(np.uint8); i=cv2.resize(i,(1500,int(1500*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(i,k,(8,24),0,.8,255,2); o.append(i)
cv2.imwrite(sys.argv[3],np.vstack(o),[1,88])

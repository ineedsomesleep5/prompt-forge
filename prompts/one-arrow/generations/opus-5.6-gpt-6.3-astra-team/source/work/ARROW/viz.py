import numpy as np, cv2
z=np.load('work/ARROW/split.npz'); x=z['x']; ps=z['ps']; K1=int(z['K1']); rows=[]
for p in (.05,.12,.25,.45,.7,.95,1.2):
    J=min(np.searchsorted(ps,p),len(ps)-1); im=np.full((230,1500,3),245,'u1'); im2=np.full((230,230,3),245,'u1')
    for k in range(x.shape[1]):
        q=x[J,k]; sn=z['sn'][J,k]; c=(60,110,170) if k<K1 else (150,170,90)
        for ax,I in ((1,im),):
            pt=np.stack([20+q[:,0]*1300,115-q[:,ax+0]*700],-1)
            for i in range(len(pt)-1):
                if not sn[i]: cv2.line(I,tuple(int(a*8) for a in pt[i]),tuple(int(a*8) for a in pt[i+1]),c,1,cv2.LINE_AA,3)
        pt=np.stack([115+q[:,1]*700,115-q[:,2]*700],-1)
        for i in range(len(pt)-1):
            if not sn[i]: cv2.line(im2,tuple(int(a*8) for a in pt[i]),tuple(int(a*8) for a in pt[i+1]),c,1,cv2.LINE_AA,3)
    cv2.line(im,(20+int(p*1300),0),(20+int(p*1300),229),(0,0,255),1); cv2.putText(im,f"p={p}",(5,15),0,.5,(0,0,0),1); rows.append(np.hstack([im,im2]))
cv2.imwrite('stills/ARROW/sim.png',np.vstack(rows))

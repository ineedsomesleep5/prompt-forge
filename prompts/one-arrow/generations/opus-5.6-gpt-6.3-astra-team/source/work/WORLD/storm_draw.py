import numpy as np, cv2
d=np.load("tmp/WORLD/storm2d.npz"); bg=cv2.imread("stills/CATCH/F_G_e_0843.png").astype(np.float32)/255; T=[]
for f in (817,818,820,824,829,834,840,845):
    im=np.zeros((540,960),np.float32)
    for q,a in zip(d[str(f)],d[f"a{f}"]):
        u=np.linspace(0,1,9)[:,None]; p=np.clip(q[0,:2]*(1-u)*(1-2*u)+4*q[1,:2]*u*(1-u)+q[2,:2]*u*(2*u-1),-3000,4000); w=max(1,int(q[1,2])); x0,y0=np.maximum(0,p.min(0)-w-2).astype(int); x1,y1=np.minimum((960,540),p.max(0)+w+2).astype(int)
        if x1<=x0 or y1<=y0: continue
        l=np.zeros((y1-y0,x1-x0),np.float32); cv2.polylines(l,[np.round((p-(x0,y0))*16).astype(np.int32)],False,float(a*min(1,q[1,2])),w,cv2.LINE_AA,4); s=im[y0:y1,x0:x1]; s[:]=1-(1-s)*(1-l)
    o=(np.clip(bg*(1-im[...,None])+im[...,None]*np.array((.55,.52,.55)),0,1)*255).astype(np.uint8).copy(); cv2.putText(o,str(f),(20,40),0,1,(0,255,255),2); T.append(cv2.resize(o,(720,405)))
cv2.imwrite("stills/WORLD/storm2d.jpg",np.vstack([np.hstack(T[i:i+2]) for i in range(0,8,2)]))

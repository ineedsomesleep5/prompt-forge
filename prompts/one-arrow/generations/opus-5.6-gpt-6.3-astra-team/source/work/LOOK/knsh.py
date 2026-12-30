import numpy as np,cv2
for f in (45,95,110,521,697,306,470,800):
    a,b=(np.load(f"tmp/LOOK/kn/{k}_{f}.npy") for k in ("old","new")); d=np.abs(a.astype(int)-b).max(-1); print(f,"share changed >4: %.3f %%"%(100*(d>4).mean()),"max",d.max(),"mean diff %.3f"%d.mean())
c=[]
for f,(x,y) in ((45,(320,165)),(45,(700,365)),(95,(160,280))):
    for k in ("old","new"): g=np.load(f"tmp/LOOK/kn/{k}_{f}.npy"); x0,y0=max(0,x-120),y-90; c.append(cv2.resize(g[y0:y0+180,x0:x0+240],(640,480),interpolation=cv2.INTER_CUBIC))
cv2.imwrite("tmp/LOOK/kncrop.png",np.vstack([np.hstack(c[0::2]),np.hstack(c[1::2])]))

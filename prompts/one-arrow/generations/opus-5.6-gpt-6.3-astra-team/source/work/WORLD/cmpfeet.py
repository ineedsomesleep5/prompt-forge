"""feet_new against the live feet, and hill shade of the wide map right of A: cmpfeet.py out.jpg"""
import sys, numpy as np, cv2, scipy.ndimage as ni
a=np.load("tmp/WORLD/feet_base.npz"); b=np.load("tmp/WORLD/feet_new.npz"); r=float(a["r"]); D=(b["z"]-a["z"]); X=float(a["x0"])+r*np.arange(D.shape[0]); Y=float(a["y0"])+r*np.arange(D.shape[1])
def st(x0,x1,y1):
    s=D[(X>=x0)&(X<x1)][:,np.abs(Y)<y1]*100; print(f"x {x0}-{x1} |y|<{y1}: mean {s.mean():+.2f} cm, p1 {np.percentile(s,1):+.2f}, p99 {np.percentile(s,99):+.2f}, max|{np.abs(s).max():.2f}|, share>1cm {np.mean(np.abs(s)>1):.3f}")
for w in ((-34,2,60),(2,27,9),(27,56,9),(56,70,30),(70,76,30),(76,79,26),(79,81.2,.9),(81,90,26),(90,100,26),(100,116,60)): st(*w)
d=np.load("tmp/WORLD/wide.npz"); r=float(d["r"]); Z=d["z"][int((68+34)/r):int((112+34)/r), int((62-28)/r):int((62+28)/r)].astype(np.float32)
gx,gy=np.gradient(Z,r); n=np.stack([-gx,-gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); L=np.array([.75,-.35,.32]); L/=np.linalg.norm(L)
im=(np.clip((n@L)*1.5,0,1)*255).astype(np.uint8); cv2.imwrite(sys.argv[1], np.flipud(im.T), [1,88]); print(im.shape)

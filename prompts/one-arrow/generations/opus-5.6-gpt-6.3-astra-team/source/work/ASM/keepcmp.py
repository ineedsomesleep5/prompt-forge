"""keepcmp.py f tagA,tagB,tagC out.png [cx cy]  same pictures side by side: crop x2 and the whole"""
import sys, OpenEXR, numpy as np, cv2
f, T, out = sys.argv[1], sys.argv[2].split(","), sys.argv[3]
def rd(p):
    with OpenEXR.File(p, separate_channels=True) as e: c={k:v.pixels for q in e.parts for k,v in q.channels.items() if "Combined" in k and k[-1] in "RGB"}
    return np.stack([c[k] for k in sorted(c,key=lambda k:"BGR".index(k[-1]))],-1).astype("f4")
I=[rd(f"work/ASM/cost/k{f}_{t}.exr") for t in T]; g=lambda x:(np.clip(x*2,0,1)**(1/2.2)*255).astype("u1"); h,w=I[0].shape[:2]
if len(sys.argv)>5: cx,cy=int(sys.argv[4]),int(sys.argv[5])
else: d=np.abs(I[0]-I[-1]).sum(-1); cy,cx=np.unravel_index(cv2.blur(np.minimum(d,.3),(161,161)).argmax(),d.shape)
y=min(max(cy-135,0),h-270); x=min(max(cx-160,0),w-320)
for t,i in zip(T[1:],I[1:]): print(t,"rel diff",float(np.abs(i-I[0]).mean()/I[0].mean()))
cv2.imwrite(out,np.vstack([np.hstack([cv2.resize(g(i[y:y+270,x:x+320]),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC) for i in I]),np.hstack([cv2.resize(g(i),(640,360)) for i in I])]))

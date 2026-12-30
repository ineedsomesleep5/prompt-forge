import sys; sys.path[:0]=["post","work/LOOK"]; import numpy as np,cv2,grade; from lg import load
h=grade.haze; F=h.fires(); K=[q for q in F if q["name"] not in ("FIRE_L_AB1","FIRE_L_AB2")]; print(len(F),len(K))
for f in (764,775,790,812,830,846):
    G,m=load(f"render/film/{f:04d}.exr"); r=[]
    for L in (F,K): h.fires=lambda L=L:L; r.append(grade.grade(np.ascontiguousarray(G[""]),m,f,{}).astype(np.float32))
    d=r[0]-r[1]; b=cv2.blur(np.abs(d).max(-1),(31,31)); print(f,"mean",np.abs(d).mean().round(3),"max block",b.max().round(1),"at",[int(v) for v in np.unravel_index(b.argmax(),b.shape)[::-1]],flush=True)

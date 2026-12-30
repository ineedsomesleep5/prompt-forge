"""clear.py  closest approach of the lens and the arrow to the layout: hats / shoulders / spears near the lane (reads core/army_layout.npz or the staged one)   clear.py [npz] f0 f1"""
import sys, json, numpy as np; sys.path.insert(0,'core'); import path
p=sys.argv[1]; f0,f1=int(sys.argv[2]),int(sys.argv[3]); L=np.load(p); print({k:L[k].shape for k in L.files})
F={e['n']:e for e in json.load(open('core/cams/FILM.json'))['f']}; fr=range(f0,f1+1); C=np.array([F[f]['loc'] for f in fr]); T=np.array([path.tip(f) for f in fr])
m=L['men']; k=(m[:,0]>C[0,0]-1)&(m[:,0]<T[-1,0]+1)&(np.abs(m[:,1])<1.3); q=m[k]; o=np.argsort(q[:,0])
for r in q[o]:
    d=np.linalg.norm(C[:,:2]-r[:2],axis=1); i=d.argmin(); print(f"man x {r[0]:.2f} y {r[1]:+.2f} yaw {np.degrees(r[2]):.0f} var {int(r[4])} h {r[3]:.2f}  lens passes at f{f0+i}, {d[i]:.2f} m, lens z {C[i,2]:.2f}")

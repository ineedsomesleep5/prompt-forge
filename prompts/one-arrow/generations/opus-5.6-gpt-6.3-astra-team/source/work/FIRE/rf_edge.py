import sys, numpy as np; sys.path[:0]=["post"]; import grade as G
for t in sys.argv[1:]:
    for f in (756,757):
        try: a,_=G.read(f"stills/FIRE/F_{t}_{f:04d}.exr")
        except Exception as e: continue
        x0=200 if f==756 else 258; s=a[0:14,x0:x0+230]; print(t,f,"strip mean",s.reshape(-1,3).mean(0).round(3),"max",s.reshape(-1,3).max(0).round(2))

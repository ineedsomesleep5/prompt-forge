"""python work/LOOK/jumps.py dir a b : candidate grade on small pictures, prints frames where brightness or colour steps out of the local trend (flash, seam)"""
import json,sys,os; os.dup2(os.open(os.devnull,os.O_WRONLY),2); sys.path.insert(0,"post"); import grade, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
g=json.load(open("tmp/LOOK/grade_new.json")); d,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fr=[f for f in range(a,b+1) if __import__("os").path.exists(f"{d}/F_{f:04d}.exr")]
def one(f):
    x,m=grade.read(f"{d}/F_{f:04d}.exr"); q=2; i=grade.grade(np.ascontiguousarray(x[::q,::q]),np.ascontiguousarray(m[::q,::q]),f,{**g["base"],**{k:grade.curve(p,f) for k,p in g["tracks"].items()},"grain":0,"steady":0}); return i.reshape(-1,3).mean(0)
V=np.array([one(f) for f in fr]); D=V[1:-1]-(V[:-2]+V[2:])/2; n=np.abs(D).max(1); k=np.argsort(-n)[:8]
print(f"{len(fr)} frames, mean level {V.mean(0).round(1)}, typical step {np.median(n):.2f}; largest:", [(fr[i+1],round(float(n[i]),2)) for i in k])

"""python work/LOOK/cand.py out.png dir frames [cols] : sheet with the CANDIDATE grade tmp/LOOK/grade_new.json (not live)"""
import json,sys; sys.path.insert(0,"post"); import grade, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
g=json.load(open("tmp/LOOK/grade_new.json")); out,d=sys.argv[1:3]; fr=[int(x) for x in sys.argv[3].split(",")]; c=int(sys.argv[4]) if len(sys.argv)>4 else 3
def one(f):
    a,m=grade.read(f"{d}/F_{f:04d}.exr"); return grade.grade(a,m,f,{**g["base"],**{k:grade.curve(p,f) for k,p in g["tracks"].items()}})
im=[one(f) for f in fr]
for f,i in zip(fr,im): print(f,np.percentile(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(1,50,90,99)).astype(int).tolist())
w=1920//c; h=w*im[0].shape[0]//im[0].shape[1]; im=[cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA) for i in im]
while len(im)%c: im.append(np.zeros_like(im[0]))
cv2.imwrite(out,np.vstack([np.hstack(im[k:k+c]) for k in range(0,len(im),c)]))

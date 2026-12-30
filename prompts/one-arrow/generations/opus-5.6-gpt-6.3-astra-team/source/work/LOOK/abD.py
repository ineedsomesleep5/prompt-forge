import sys; sys.path[:0]=["post","work/LOOK"]; import cv2,numpy as np,grade
D=dict(haze_low=[[1,22],[380,22],[445,55],[500,55],[545,30],[590,16],[650,14],[690,12],[713,18],[729,27],[745,27],[768,22],[790,20],[864,22]],haze_bank=[[1,.15],[650,.15],[694,.19],[713,.13],[729,.085],[745,.08],[768,.11],[790,.15],[864,.15]],haze_bankw=[[1,.16],[650,.16],[694,.36],[713,.40],[729,.42],[745,.40],[768,.24],[790,.16],[864,.16]])
R=[]
for f in (697,713,729,741,757,771):
    r,m=grade.read(f"render/preview/v2/F_{f:04d}.exr"); a=grade.grade(r.copy(),m,f,{}); b=grade.grade(r.copy(),m,f,{k:grade.curve(v,f) for k,v in D.items()}); R.append(np.hstack([a,b])); print(f,[np.percentile(cv2.cvtColor(q,cv2.COLOR_BGR2GRAY),(1,10,50,90)).astype(int).tolist() for q in (a,b)])
o=np.vstack(R); s=1600/o.shape[1]; cv2.imwrite("tmp/LOOK/abD.png",cv2.resize(o,None,fx=min(1,s),fy=min(1,s),interpolation=cv2.INTER_AREA))

"""bankcmp.py out.png : old bank | tracks A | tracks B, phone width"""
import sys; sys.path[:0]=["post","work/LOOK"]; import cv2,numpy as np,grade; from lg import load
A=dict(bw=[[650,.16],[702,.36],[745,.36],[776,.2],[792,.16]],b=[[650,.15],[702,.2],[745,.2],[776,.16],[792,.15]])
B=dict(bw=[[650,.16],[702,.3],[745,.3],[776,.2],[792,.16]],b=[[650,.15],[702,.24],[745,.24],[776,.16],[792,.15]])
R=[]
for t,f in (("rk2",687),("rk2",715),("rk2",737),("rk2",753),("b7b",771)):
    G,m=load(f"stills/LOOK/F_{t}_{f:04d}.exr"); a=np.ascontiguousarray(G[""]); r=[]
    for T in (None,A,B):
        ex={} if T is None else dict(haze_bankw=grade.curve(T["bw"],f),haze_bank=grade.curve(T["b"],f)); g=grade.grade(a,m,f,ex); r.append(cv2.resize(g,(640,360),interpolation=cv2.INTER_AREA))
    R.append(np.hstack(r))
cv2.imwrite(sys.argv[1],np.vstack(R))

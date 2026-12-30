import sys; sys.path.insert(0,"post"); import grade, numpy as np
off=dict(grain=0,halation=0,glare=0,veil=0,vignette=0,weave=0,overscan=0,breath=0,barrel=0,corner=0,exposure=0.45)
for body in ((1,.36,.06),(1,.55,.16),(.42,.66,1.)):
    a=np.zeros((60,960,3),np.float32); L=np.geomspace(.05,16,960); a[:]=np.float32(body)[None,None]*L[None,:,None]; print(body)
    for x in (.25,.45,.7):
        o=grade.grade(a,None,300,dict(off,crosstalk=x)); print("  xt",x,[tuple(int(v) for v in o[30,int(np.searchsorted(L,q))][::-1]) for q in (.1,.3,.8,1.5,3,6,12)])

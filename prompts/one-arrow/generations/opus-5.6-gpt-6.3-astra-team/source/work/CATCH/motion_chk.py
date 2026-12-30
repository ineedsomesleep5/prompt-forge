import sys; sys.path.insert(0,'core'); from common import *; import samurai as S, catch as C, time
t=time.time(); pr=None; rows=[]
for f in range(660,849):
    p,D=C.solve(f); W=S.place_matrix(p); e=W@D['forearm.R']@S.J['forearm.R'][0]; w=W@D['hand.R']@S.J['hand.R'][0]; h=(W@D['hold.R']).translation; c=W@D['head']@C.CORNEA; r=[]
    with C.mygrip(): S.solve(p,r)
    rows.append((f,e,w,h,c,r[0])); 
    if pr:
        de=(e-pr[1]).length*1000
        if f%6==0 or de>70 or 764<=f<=770: print('M',f,'elbow',[round(x,3) for x in e],'d%.0f'%de,'hand',[round(x,3) for x in h],'eye',[round(x,4) for x in c],r[0][5:])
    pr=rows[-1]
print('time',time.time()-t)

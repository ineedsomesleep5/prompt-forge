import sys; sys.path.insert(0,'core'); from common import *; import fighters as FT, battle as BT, samurai as SM, numpy as np
c=lambda f:FT.clock(f,'cross1')
print('FLAT mm',[(f,round(10*(BT.ring(c(f),105,.030)+.22*BT._sm(BT.HIT,BT.HIT+.03,c(f))),1)) for f in list(range(333,350,2))+list(range(365,400,2))])
M=FT.men(); J=SM.J
for n in M:
    p=BT.P[M[n]['pose']]; W=M[n]['M']@SM.place_matrix(p); r={}
    for s in 'RL':
        X=[W@(SM.solve(BT.moved(p,FT.clock(f,n)))['foot.'+s]@J['foot.'+s][1]) for f in (300,320,340,360,380,400,420)]; r[s]=max((a-b).length for a in X for b in X)*100
    print('FEET %-9s R %.1f cm L %.1f cm'%(n,r['R'],r['L']))

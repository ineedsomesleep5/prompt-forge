import sys; sys.path[:0]=['core','work/ARMY']
import numpy as np, parts as Q, armour_kit as K
class M(dict):
    def __missing__(s,k): return k
G=[]; og=Q.ogrid
def ogrid(mb,P,mat,cen,col=None): G.append((mat,P.copy(),None if col is None else col.copy())); og(mb,P,mat,cen,col)
Q.ogrid=ogrid; mb=Q.PB(); Q.eyes(mb,M(),np.array([.15,.078,.047]),124,Q.rng(1))
for mat,P,col in G[:2]:
    print(mat,P.shape,'x',P[...,0].min().round(4),P[...,0].max().round(4),'y',P[...,1].min().round(4),P[...,1].max().round(4),'z',P[...,2].min().round(4),P[...,2].max().round(4),'nan',np.isnan(P).sum())
P=G[1][1]; col=G[1][2]
for j in (0,18,36,54): print('phi',j*5,[tuple(P[i,j].round(4)) for i in (0,2,8,16)], col[[0,2,8,16],j].round(3).tolist())

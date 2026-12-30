"""no render: how much do my men move? cm between film frames, distance of the two crossing blades, reach of the arms"""
import sys; sys.path.insert(0,'core'); from common import *; import numpy as np, fighters as FT, battle as BT, samurai as SM, path as PT, re, json
R={r["n"]:r for r in json.load(open(P("core","cams","FILM.json")))["f"]}; M=FT.men(); fr=[313,325,335,344,353,363,372,380,385,392,400,410,420,430]
print('BONES',list(SM.solve(BT.P['CUT']).keys()))
L={'katana':.71,'yari':2.1,'naginata':1.7}
def pts(n,f):
    m=M[n]; p=BT.P[m['pose']]; q=BT.moved(p,FT.clock(f,n)); r=[]; D=SM.solve(q,r); W=m['M']@SM.place_matrix(p); tip=W@(D['sword']@Vector((0,0,L.get(p.get('weapon'),0)))); g=W@(D['sword']@Vector((0,0,.06)))
    return dict(tip=tip,grd=g,head=W@(D['head']@Vector((0,-.02,1.70))),chest=W@(D['chest']@Vector((0,0,1.3))),pel=W@(D['pelvis']@Vector((0,0,1.0)))),r
for n in M:
    A={f:pts(n,f)[0] for f in fr}; p=M[n]['M'].translation; vis=[f for f in fr if (Vector(R[f]['loc'])-p).x<0 and abs((Vector(R[f]['loc'])-p).x)<9]
    if len(vis)>1: a,b=vis[0],vis[-1]; print('%-9s f%d-%d '%(n,a,b),{k:round((A[b][k]-A[a][k]).length*100,1) for k in A[a]})
def seg(a,b,c,d):
    u=np.linspace(0,1,400); P1=np.array(a)+(np.array(b)-np.array(a))*u[:,None]; P2=np.array(c)+(np.array(d)-np.array(c))*u[:,None]; X=np.linalg.norm(P1[:,None]-P2[None],axis=2); i=np.unravel_index(X.argmin(),X.shape); return X.min(),P1[i[0]],u[i[0]],u[i[1]]
if 'cross1' in M:
    for f in fr:
        a,ra=pts('cross1',f); b,rb=pts('cross2',f); d,c,s1,s2=seg(a['grd'],a['tip'],b['grd'],b['tip']); print('CROSS f%d gap %.1f mm at (%.3f %.3f %.3f) s %.2f %.2f'%(f,d*1000,*c,s1,s2),'heads x %.3f y %.3f / x %.3f y %.3f'%(a['head'].x,a['head'].y,b['head'].x,b['head'].y),[x for x in ra+rb if float(re.search(r'gap ([\d.]+)',x)[1])>.15])

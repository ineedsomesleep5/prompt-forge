"""Numbers of a table: python rowcheck.py stage|../../layout"""
import numpy as np, json, sys
D=sys.argv[1]; z=np.load(D+'/pieces.npz'); KJ=json.load(open(D+'/kinds.json')); nm={k['id']:k['name'] for k in KJ}
n=len(z['kind']); P=z['pos']; Q=z['quat']; k=np.array([nm[i] for i in z['kind']])
print('rows',n,'| finite',all(np.isfinite(z[a]).all() for a in ('pos','quat','scale')),'| quat err',abs(np.linalg.norm(Q,axis=1)-1).max(),'| scale',z['scale'].min(),z['scale'].max())
print('parent valid',bool(((z['parent']>=-1)&(z['parent']<n)&(z['parent']!=np.arange(n))).all()),'| hero rows',z['hero'].shape, z['hero'] if z['hero'].size<4 else int(z['hero'].sum()))
f=k=='filament'; L=z['lamp'][f]; print('filaments',f.sum(),'numbers 0..',L.max(),'unique',len(set(L.tolist())),'| gain',z['lamp_gain'].shape,z['lamp_gain'].min().round(2))
print('strand idx: strands',z['strand'].max()+1,'| tables',z['strand_top'].shape,z['strand_bot'].shape,'| highest z',P[:,2].max().round(2),'lowest',P[:,2].min().round(3),'| r max',np.hypot(P[:,0],P[:,1]).max().round(2))
r=P.round(4); u=np.unique(np.c_[r,z['kind']],axis=0); print('exact doubles',n-len(u))
h=json.load(open('../../layout/hero.json')); c=np.array(h['cam_first']); a=np.array(h['hang'])-c; d=np.linalg.norm(a); a/=d
al=(P-c)@a; off=np.linalg.norm(P-c-al[:,None]*a,axis=1)
half={q['name']:q for q in KJ}
for i in np.flatnonzero((k=='twig')&(al>-.2)&(al<d+.05)&(off<.35)): print('twig near the hero axis: along',al[i].round(3),'of',d.round(3),'off',off[i].round(3),'pos',P[i].round(3))

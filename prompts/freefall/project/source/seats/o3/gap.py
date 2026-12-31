import sys, numpy as np, json, os
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../o2',H+'/../../common']
import motion, freefall_common as fc
z=np.load(H+'/../../layout/pieces.npz'); KJ=json.load(open(H+'/../../layout/kinds.json')); nm=np.array([k['name'] for k in KJ])[z['kind']]; V=np.load(H+'/stage/allverts.npz'); h=int(z['hero'])
def rot(q): w,x,y,s=q; return np.array([[1-2*(y*y+s*s),2*(x*y-s*w),2*(x*s+y*w)],[2*(x*y+s*w),1-2*(x*x+s*s),2*(y*s-x*w)],[2*(x*s-y*w),2*(y*s+x*w),1-2*(x*x+y*y)]])
W=lambda i,p,q,n=None:(V[(nm[i] if n is None else n)]*z['scale'][i])@rot(q[i]).T+p[i]
p,q,_=motion.state(float(fc.phys(1)))[:3]; s=np.flatnonzero(z['strand']==z['strand'][h]); s=s[np.argsort(z['idx'][s])]; print('hero strand',[str(nm[i]) for i in s])
a=s[list(s).index(h)-1]; A,B=W(a,p,q),W(h,p,q); print('GAP bead above',nm[a],'lowest point',A[:,2].min().round(5),'hero ring top',B[:,2].max().round(5),'gap mm',round(1000*(A[:,2].min()-B[:,2].max()),2),'horizontal offset mm',(1000*(p[a]-p[h])[:2]).round(2))
for f in (670,690,715):
    p,q,sc=motion.state(float(fc.phys(f)))[:3]; d=np.linalg.norm(p-p[h],axis=1); vis=np.asarray(sc)>0; c=[i for i in np.argsort(d)[:12] if i!=h and d[i]<.30 and vis[i]]
    for i in c:
        # glass solid of the hero from its face planes, vertices of the other piece inside it?
        F=V['hero_planes']; X=(W(i,p,q)-p[h])@rot(q[h]); ins=(X@F[:,:3].T-F[:,3]).max(1); K='planes_'+nm[i]; t=''
        if K in V.files: G=V[K]; Y=((W(h,p,q,'hero_drop')-p[i])@rot(q[i]))/z['scale'][i]; t='| hero vertices in it: deepest mm %.2f'%(-1000*(Y@G[:,:3].T-G[:,3]).max(1).min())
        print(f,nm[i],'row',i,'centre distance mm',round(1000*d[i]),'| its vertices in the hero: deepest mm %.2f'%(-1000*ins.min()),t)

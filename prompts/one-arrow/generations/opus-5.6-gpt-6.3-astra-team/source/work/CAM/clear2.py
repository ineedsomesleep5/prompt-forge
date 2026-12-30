"""clear2.py NPZ f0 f1   true clearances: every spear shaft against lens and arrow; hat tops under the lens"""
import sys, json, numpy as np; sys.path.insert(0,'core'); import path; from ground import ground_z as GZ
L=np.load(sys.argv[1]); f0,f1=int(sys.argv[2]),int(sys.argv[3]); stage='stage' in sys.argv[1]
F={e['n']:e for e in json.load(open('core/cams/FILM.json'))['f']}; g=np.arange(f0,f1+.01,.25); ip=lambda f:np.array(F[int(f)]['loc'])*(1-f%1)+np.array(F[int(f)+1]['loc'])*(f%1)
C=np.array([ip(f) for f in g]); T=np.array([path.tip(f) for f in g]); AX=np.array([path.axis(f) for f in g])
S=L['spears']; S=S[(S[:,0]>C[0,0]-4)&(S[:,0]<T[-1,0]+4)&(np.abs(S[:,1])<4)]; out=[]
for s in S:
    p=s[:2]; o=np.array([s[0]+s[2],s[1]+s[3],float(GZ(s[0],s[1]))+s[4]]); d=s[5:8]/np.linalg.norm(s[5:8]); a,b=o-d*s[8],o+d*s[9]; t=np.clip(((C-a)@d)/np.linalg.norm(b-a),0,1)[:,None]; q=a+t*(b-a); dl=np.linalg.norm(q-C,axis=1); i=dl.argmin()
    m=9
    for k in np.linspace(0,.95,16): x=T-AX*k; t=np.clip(((x-a)@d)/np.linalg.norm(b-a),0,1)[:,None]; m=min(m,np.linalg.norm(a+t*(b-a)-x,axis=1).min())
    out.append((dl[i],m,g[i],s[0],s[1],d.round(2).tolist(),(q[i]-C[i]).round(2).tolist()))
print('SPEARS  lens m | arrow m | frame | foot | direction | from the lens')
for o in sorted(out,key=lambda o:min(o[0],o[1]*2))[:9]: print(f"  {o[0]:.3f} | {o[1]:.3f} | f{o[2]:.1f} | {o[3]:.2f},{o[4]:+.2f} | {o[5]} | {o[6]}")
meta=json.load(open(('work/ARMY/stage/' if stage else 'core/')+'army_meta.json'))['soldiers']; M=L['men']; M=M[(M[:,0]>C[0,0]-.5)&(M[:,0]<T[-1,0]+.5)&(np.abs(M[:,1])<1.1)]; print('HATS  centre | brim z | nearest lens: horizontal, lens above brim | arrow: horizontal, above brim')
for m in M:
    c,s=np.cos(m[2]),np.sin(m[2]); h=np.array(meta[int(m[4])].get('hat',(0,0,1.76)))*m[3]; P=np.array([m[0]+c*h[0]-s*h[1],m[1]+s*h[0]+c*h[1],float(GZ(m[0],m[1]))+h[2]]); r=[]
    for Q in (C,T): e=np.linalg.norm(Q[:,:2]-P[:2],axis=1); i=e.argmin(); r+=[g[i],e[i],Q[i,2]-P[2]]
    if r[1]<.62 or r[4]<.5: print(f"  {P[0]:.2f},{P[1]:+.2f} z {P[2]:.2f} | f{r[0]:.0f} {r[1]:.2f} {r[2]:+.2f} | f{r[3]:.0f} {r[4]:.2f} {r[5]:+.2f}")

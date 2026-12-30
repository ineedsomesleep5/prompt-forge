"""the catching hand: one simulated glove shape per film frame. -> glove.npz  (C_v = closed at f773, C_k1.. = KF)"""
import sys,json,time; sys.path.insert(0,'work/CATCH/hand')
src=open('work/CATCH/hand/simgrip.py').read(); src=src[:src.index("def wristrot")]; src=src.replace("grasp.json'))","grasp.json'))"); exec(src)
KF=[700,744,752,758,760,761,762,763,764,765,766,767,768,769,770]; END=773
g=g['C']; B=np.array(g['B']); fd=np.array(g['fdir']); P=np.array(g['p']); d2r=np.pi/180
def wristrot(p,fd):
    G=B@R.from_rotvec(p[:3]).as_matrix(); h=G.T@(-fd); ax=np.cross([0,0,1.],h); return nrm(ax)*np.arcsin(np.linalg.norm(ax))
wr=wristrot(P,fd)
def flat_(a): return np.array(a,float)*d2r
OPEN=dict(index=(4,-11,30,14),middle=(8,-3,34,18),ring=(12,4,36,18),pinky=(10,14,30,16)); REL=dict(index=(26,-3,40,20),middle=(32,0,46,24),ring=(36,2,48,24),pinky=(38,5,44,22))
def vec(tab,th):
    q=P.copy(); q[6:8]*=.1; q[8:11]=np.array(th[:3]); q[11:13]=flat_(th[3:])
    for i,f in enumerate(FN): q[13+4*i:17+4*i]=flat_(tab[f])
    return q
qO=vec(OPEN,(-.15,-.25,-.2,6,12)); qR=vec(REL,(.1,.0,.0,12,20))
SC_=dict(pinky=(759.5,765.4),ring=(760.2,766.2),middle=(761.0,767.0),index=(761.8,768.0),thumb=(763.0,769.4))
sm=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1))
def pose(t):
    o=sm((t-742)/15.); q=qR*(1-o)+qO*o
    def k(a): u=np.clip((t-a[0])/(a[1]-a[0]),0,1); return u**1.35
    for i,f in enumerate(FN):
        s=slice(13+4*i,17+4*i); w=k(SC_[f]); u=np.array([w**1.25,w,w**.8,w**.9]); q[s]=q[s]*(1-u)+P[s]*u     # the tips lead, the knuckle follows
    w=k(SC_['thumb']); q[8:13]=q[8:13]*(1-w)+P[8:13]*w; w=k(SC_['pinky']); q[6:8]=q[6:8]*(1-w)+P[6:8]*w
    if t>768.5: x=np.clip((t-768.5)/4.,0,1); q[13:29:4]+=2.5*d2r*x; q[15:29:4]+=2.0*d2r*x
    q[:6]=P[:6]; return q
T_=[700,720,744]+list(np.arange(746,758,1.))+list(np.arange(758,771,.5))+[771,772,773]; T_=sorted(set(float(x) for x in T_)); poses=[rig.fk(pose(t),B,wr) for t in T_]; marks=[T_.index(float(x)) for x in KF+[END]]
t0=time.time(); v,i=sim(rig,m,W,poses,seed=11,marks=marks,it=12); print('sim s',round(time.time()-t0,1),'strain',np.percentile(i['strain'],[1,50,99]).round(3))
sn=[flat(x,(GA,GB,GN,-1.,1.)) if t>=764 else x for x,t in zip(i['snaps'],KF+[END])]
sd0,su0,sk0=sd,su,sk
o={k:v_ for k,v_ in o.items()}; mi=np.ones(3); Rm,T=poses[marks[-1]]; o.update(C_v=sn[-1],C_f=m.f,C_strain=i['strain'],C_contact=i['contact'],C_Rm=Rm,C_T=T,C_mir=mi,KF=np.array(KF))
for j,x in enumerate(sn[:-1]): o[f'C_k{j+1}']=x; o[f'C_Rm{j+1}'],o[f'C_T{j+1}']=poses[marks[j]]
np.savez('work/CATCH/hand/glove.npz',**o)
a=np.arange(24)/24*2*np.pi; z=np.array([-.25,.12]); sv=np.array([[GA*np.cos(t),GA*np.sin(t),q] for q in z for t in a]); ii=np.arange(24); sf=np.stack([ii,np.roll(ii,-1),np.roll(ii,-1)+24,ii+24],1)
import cv2
# camera of B7: shaft horizontal, point right. view from hand -x -y
rows=[]
for vdir in ((-1,-.9,.15),(-.2,-1,.2)):
    I=[]
    for k in (2,4,7,9,11,13,15):
        x=sn[k]; S=wview.Scene({'grip':(sv,sf),'H':(x,m.f)}); im=S.shot((.01,.01,-.045),vdir,.10,340); I.append(cv2.rotate(im,cv2.ROTATE_90_CLOCKWISE))
    rows.append(np.hstack(I))
cv2.imwrite('stills/CATCH/hand1.png',np.vstack(rows))
S=wview.Scene({'grip':(sv,sf),'H':(sn[-1],m.f)}); cv2.imwrite('stills/CATCH/hand1_big.png',np.hstack([cv2.rotate(S.shot((.01,.01,-.045),v_,.075,700),cv2.ROTATE_90_CLOCKWISE) for v_ in ((-1,-.9,.15),(-.3,.9,.4))]))

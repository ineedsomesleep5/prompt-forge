"""XPBD cloth on the GPU (warp), any pose. sim.py KEY GARMENTS(A|B) [h_mm]   reads data/pose_KEY.json (pose.py export), writes data/sim_KEY.npz. All in dressing space: the man at the origin faces +X."""
import sys,os,json,time,numpy as np; os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))); sys.path.insert(0,'work/POSE/cloth')
import warp as wp, numba as nb; from scipy.spatial import cKDTree; from scipy.spatial.transform import Rotation as Rot, Slerp
import garm
wp.config.quiet=True; wp.init(); DEV='cuda:0'
E=lambda k,d:float(os.environ.get(k,d)); TAG=os.environ.get('TAG','')
KEY,F=sys.argv[1],sys.argv[2]; H=float(sys.argv[3])/1000 if len(sys.argv)>3 else .0055
D=dict(np.load('work/POSE/cloth/data/body.npz')); bones=[str(b) for b in D['bones']]; par=D['par']; REST=D['M']
V,T,W=D['v'],D['t'],D['W']; nv=len(V)
fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N=np.zeros_like(V); [np.add.at(N,T[:,i],fn) for i in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
D['n']=N; D['J']=None
INFO=json.load(open(f'work/POSE/cloth/data/pose_{KEY}.json')); pj=INFO['bones']; PO=INFO.get('mode','CLASH'); POSE=np.array([np.array(pj[b],float).reshape(4,4) for b in bones])
IR=np.linalg.inv(REST); S10=POSE@IR; TRK=INFO.get('track'); S1=S10
if TRK: TT=np.array(TRK['tau']); SK=np.stack([np.array(TRK['bones'][b],float)@IR[i] for i,b in enumerate(bones)],1); S1=SK[0]
order=[]; 
while len(order)<len(bones): order+= [i for i in range(len(bones)) if i not in order and (par[i]<0 or par[i] in order)]
# local rotations about each joint
head=REST[:,:3,3]; loc=[None]*len(bones); dt_=[None]*len(bones)
for i in range(len(bones)):
    P=S1[par[i]] if par[i]>=0 else np.eye(4); L=np.linalg.inv(P)@S1[i]; h0=np.append(head[i],1); loc[i]=Rot.from_matrix(np.linalg.svd(L[:3,:3])[0]@np.linalg.svd(L[:3,:3])[2]).as_rotvec(); dt_[i]=(L@h0-h0)[:3]
def skin(t,off=(0,0,0)):
    S=[None]*len(bones)
    for i in order:
        P=S[par[i]] if par[i]>=0 else np.eye(4); L=np.eye(4); R_=Rot.from_rotvec(loc[i]*t).as_matrix(); L[:3,:3]=R_; L[:3,3]=head[i]+dt_[i]*t-R_@head[i]; S[i]=P@L
    S=np.array(S); S[:,:3,3]+=off; return S
print('pose reproduce err',np.abs(skin(1)-S1).max())
fw=1.0; UU=np.array(INFO.get('vel',[1.,0,0]),float); SPD=float(np.linalg.norm(UU)); UU=UU/max(SPD,1e-6); WND=np.array(INFO.get('wind',[0,.6,0]),float)     # facing +X / -X
# ---------- garments
P=[garm.robe(D,3)]
P.append(garm.trousers(D,H,1 if F=='A' else 2))
if F=='A':
    if INFO.get('tail'): P.append(garm.tail_A(H*.9))
else:
    P.append(garm.sash(H*.9,11,1.25,.34,np.radians(112),.016,1.05,name='sash1')); P.append(garm.sash(H*.9,23,.98,.30,np.radians(100),.034,1.045,name='sash2'))
P.append(garm.collar(D,4))
off=np.cumsum([0]+[len(p.x) for p in P]); X=np.concatenate([p.x for p in P]).astype(np.float32); UV=np.concatenate([p.uv for p in P]).astype(np.float32); n=len(X)
lay=np.concatenate([np.full(len(p.x),p.layer) for p in P]); pid=np.concatenate([np.full(len(p.x),i) for i,p in enumerate(P)])
Q=np.concatenate([p.quads+o for p,o in zip(P,off)]); QUV=np.concatenate([p.quv for p in P]); QP=np.concatenate([np.full(len(p.quads),i) for i,p in enumerate(P)])
tree=cKDTree(V); PW=np.zeros((n,len(bones)),np.float32); inv=np.ones(n,np.float32)
for p,o in zip(P,off):
    pi=p.pin+o; inv[pi]=0
    if p.pinbone: PW[pi,bones.index(p.pinbone)]=1
    else: PW[pi]=W[tree.query(X[pi])[1]]
# trousers hem follows the shin only
p=P[1]; hemi=np.unique(p.rows[:,-8:].ravel())+off[1]; sd=X[hemi,0]>0
_,hn=tree.query(X[hemi]); X[hemi]=V[hn]+N[hn]*.006; PW[hemi]=0; PW[hemi[sd],bones.index('shin.L')]=1; PW[hemi[~sd],bones.index('shin.R')]=1
@nb.njit
def color(I,J,n):
    m=np.zeros(n,np.int64); c=np.zeros(len(I),np.int32)
    for k in range(len(I)):
        u=m[I[k]]|m[J[k]]; b=0
        while (u>>b)&1: b+=1
        c[k]=b; m[I[k]]|=1<<b; m[J[k]]|=1<<b
    return c
groups=[]
for kind in('lr','sh','b8','b4','be','st'):
    if kind=='b8' and not any(p.layer==1 for p in P): continue
    I=np.concatenate([p.cons[kind]+o for p,o in zip(P,off) if kind!='b8' or p.layer==1]); L=np.concatenate([p.rl[kind] for p in P if kind!='b8' or p.layer==1]); 
    k=(inv[I[:,0]]+inv[I[:,1]]>0)&(I[:,0]!=I[:,1]); I,L=I[k],L[k]
    sel=[slice(None)] if kind!='lr' else None
    c=color(I[:,0].astype(np.int64),I[:,1].astype(np.int64),n)
    for q in range(c.max()+1): g=c==q; groups.append((kind,wp.array(I[g].astype(np.int32),dtype=wp.vec2i,device=DEV),wp.array(L[g].astype(np.float32),device=DEV)))
print('verts',n,'quads',len(Q),'groups',len(groups),[(p.name,len(p.x)) for p in P])
# body attributes: clearance per layer, max distance (armour hull in front of the thighs)
B=np.array(bones); dom=B[W.argmax(1)]; z=V[:,2]
base=np.full(nv,.003); ar=np.load(f'work/POSE/cloth/data/arm_{F}.npz'); av=ar['v']; an=ar['n'].astype(str)
@wp.kernel
def clr(bv:wp.array(dtype=wp.vec3),bn:wp.array(dtype=wp.vec3),pt:wp.array(dtype=wp.vec3),np_:int,lo:wp.array(dtype=float),hi:wp.array(dtype=float)):
    k=wp.tid(); a=float(9.0); b=float(-9.0); p=bv[k]; n=bn[k]
    for j in range(np_):
        d=pt[j]-p; h=wp.dot(d,n)
        if h>-0.004 and h<0.13:
            if wp.length_sq(d-n*h)<0.00017: a=wp.min(a,h); b=wp.max(b,h)
    lo[k]=a; hi[k]=b
def clear(pts,mode,BV,BN):
    q=[wp.array(np.asarray(z_,np.float32),dtype=wp.vec3,device=DEV) for z_ in (BV,BN,pts)]; lo=wp.zeros(nv,dtype=float,device=DEV); hi=wp.zeros(nv,dtype=float,device=DEV)
    wp.launch(clr,nv,[*q,len(pts),lo,hi],device=DEV); r=(lo if mode==0 else hi).numpy(); return np.where(np.abs(r)>8,np.nan,r)
# final pose of the body, armour as POSE has hung it
Vp=np.einsum('vb,bij,vj->vi',W,S10[:,:3,:3],V)+W@S10[:,:3,3]; f_=np.cross(Vp[T[:,1]]-Vp[T[:,0]],Vp[T[:,2]]-Vp[T[:,0]]); Np=np.zeros_like(Vp); [np.add.at(Np,T[:,i],f_) for i in range(3)]; Np/=np.linalg.norm(Np,axis=1,keepdims=True)+1e-12
def smooth_(A_,lo,it=12):
    A_=A_.copy(); e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]])
    for _ in range(it):
        q=np.zeros(nv); c=np.zeros(nv); np.add.at(q,e[:,0],A_[e[:,1]]); np.add.at(q,e[:,1],A_[e[:,0]]); np.add.at(c,e.ravel(),1); m_=np.where(c>0,q/np.maximum(c,1),A_); A_=np.minimum(A_,m_) if lo else np.maximum(A_,m_)
    return A_
def attrs(pts,names,BV,BN):
    leg=(np.char.find(names,'haidate')>=0)|(np.char.find(names,'suneate')>=0); body_=leg|(np.char.find(names,'CUI')>=0)
    inn,out=clear(pts[leg],0,BV,BN),clear(pts[body_],1,BV,BN)
    return smooth_(np.where(np.isnan(inn),.16,np.maximum(inn-.003,.009)),True),smooth_(np.where(np.isnan(out),.012,out+.006),False)
maxd,thick1=attrs(av,an,V,N); ap=f'work/POSE/cloth/data/armp_{KEY}.npz'
if os.path.exists(ap): d_=np.load(ap); maxdP,thickP=attrs(d_['v'],d_['n'].astype(str),Vp,Np)
else: print('no posed armour'); maxdP,thickP=maxd,thick1
sx=np.sign(V[:,0]); tight=((np.char.startswith(dom,'thigh')&(z>.52))|((dom=='pelvis')&(z<.98)))&(N[:,1]<.30)&(sx*N[:,0]>-.45)
lim=smooth_(np.where(tight,.024,.16),True,4); maxd=np.minimum(maxd,lim); maxdP=np.minimum(maxdP,lim)
print('clearance rest/posed',np.percentile(thick1,[50,95]).round(3),np.percentile(thickP,[50,95]).round(3))
wa=lambda a,dt=None: wp.array(np.asarray(a),dtype=dt or (wp.int32 if np.asarray(a).dtype.kind=='i' else wp.float32),device=DEV)
x=wa(X,wp.vec3); v=wp.zeros(n,wp.vec3,device=DEV); xp=wp.zeros(n,wp.vec3,device=DEV); im=wa(inv); layer=wa(lay.astype(np.int32)); pida=wa(pid.astype(np.int32)); uva=wa(UV,wp.vec2)
nrm=wp.zeros(n,wp.vec3,device=DEV); tri=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]).astype(np.int32); tria=wa(tri,wp.vec3i)
dl=wp.zeros(n,wp.vec3,device=DEV); hitf=wp.full(n,-1,wp.int32,device=DEV); hitb=wp.zeros(n,wp.vec2,device=DEV)
bw_i=np.argsort(-W,1)[:,:4]; bw=np.take_along_axis(W,bw_i,1); bw/=bw.sum(1,keepdims=True)
bi=wa(bw_i.astype(np.int32),wp.vec4i); bwa=wa(bw.astype(np.float32),wp.vec4); br=wa(V.astype(np.float32),wp.vec3)
pw_i=np.argsort(-PW,1)[:,:4]; pw=np.take_along_axis(PW,pw_i,1); pw/=np.maximum(pw.sum(1,keepdims=True),1e-9)
# pins: robe on the skin, trousers waist and hem gathered on their ring
XR=X.copy(); pr=wa(XR,wp.vec3); pi_=wa(pw_i.astype(np.int32),wp.vec4i); pwa=wa(pw.astype(np.float32),wp.vec4)
mesh=wp.Mesh(points=wa(V.astype(np.float32),wp.vec3),indices=wa(T.ravel().astype(np.int32))); bvel=wp.zeros(nv,wp.vec3,device=DEV); bold=wp.clone(mesh.points)
tb=wa(base.astype(np.float32)); t1=wa(thick1.astype(np.float32)); mx=wa(maxd.astype(np.float32)); bti=wa(T.astype(np.int32),wp.vec3i)
TH=H*.95; grid=wp.HashGrid(128,128,128,device=DEV)
@wp.kernel
def lbs(r:wp.array(dtype=wp.vec3),i:wp.array(dtype=wp.vec4i),w:wp.array(dtype=wp.vec4),M:wp.array(dtype=wp.mat44),out:wp.array(dtype=wp.vec3),im:wp.array(dtype=float),pins:int):
    k=wp.tid()
    if pins==1 and im[k]>0.0: return
    p=wp.vec3(0.0,0.0,0.0)
    for a in range(4): p+=w[k][a]*wp.transform_point(M[i[k][a]],r[k])
    out[k]=p
@wp.kernel
def tnorm(x:wp.array(dtype=wp.vec3),t:wp.array(dtype=wp.vec3i),nn:wp.array(dtype=wp.vec3)):
    f=t[wp.tid()]; c=wp.cross(x[f[1]]-x[f[0]],x[f[2]]-x[f[0]]); wp.atomic_add(nn,f[0],c); wp.atomic_add(nn,f[1],c); wp.atomic_add(nn,f[2],c)
@wp.kernel
def predict(x:wp.array(dtype=wp.vec3),v:wp.array(dtype=wp.vec3),xp:wp.array(dtype=wp.vec3),im:wp.array(dtype=float),nn:wp.array(dtype=wp.vec3),uv:wp.array(dtype=wp.vec2),dt:float,wind:wp.vec3,damp:float,t:float,cd:float,ref:wp.vec3,lay:wp.array(dtype=int),turb:float):
    k=wp.tid(); xp[k]=x[k]
    if im[k]==0.0: return
    m=wp.normalize(nn[k]); p=x[k]; s=wp.rand_init(7)
    g=wp.vec3(wp.noise(s,wp.vec4(p[0]*4.0,p[1]*4.0,p[2]*4.0,t*7.0)),wp.noise(s,wp.vec4(p[0]*4.0+31.0,p[1]*4.0,p[2]*4.0,t*7.0)),wp.noise(s,wp.vec4(p[0]*4.0,p[1]*4.0+57.0,p[2]*4.0,t*7.0)))
    wl=wp.length(wind); a=wind+g*(turb*wl)-v[k]; vn=wp.dot(a,m)
    c=cd
    if lay[k]<1: c=cd*0.25
    f=wp.clamp(vn*wp.abs(vn),-160.0,160.0)*c*m+a*0.25*c
    v[k]=(v[k]+(wp.vec3(0.0,0.0,-9.81)+f)*dt-(v[k]-ref)*damp*dt)
    x[k]=p+v[k]*dt
@wp.kernel
def dist(x:wp.array(dtype=wp.vec3),im:wp.array(dtype=float),c:wp.array(dtype=wp.vec2i),L:wp.array(dtype=float),mode:int,al:float):
    k=wp.tid(); i=c[k][0]; j=c[k][1]; d=x[i]-x[j]; l=wp.length(d)+1e-9; C=l-L[k]
    if mode==1 and C<0.0: return
    if mode==2 and C>0.0: return
    q=C/((im[i]+im[j]+al)*l); x[i]=x[i]-d*(q*im[i]); x[j]=x[j]+d*(q*im[j])
@wp.kernel
def query(m:wp.uint64,x:wp.array(dtype=wp.vec3),hf:wp.array(dtype=int),hb:wp.array(dtype=wp.vec2)):
    k=wp.tid(); q=wp.mesh_query_point_sign_normal(m,x[k],0.16); hf[k]=-1
    if q.result: hf[k]=q.face; hb[k]=wp.vec2(q.u,q.v)
@wp.kernel
def body(m:wp.uint64,x:wp.array(dtype=wp.vec3),xp:wp.array(dtype=wp.vec3),im:wp.array(dtype=float),hf:wp.array(dtype=int),hb:wp.array(dtype=wp.vec2),bf:wp.array(dtype=wp.vec3i),tb:wp.array(dtype=float),t1:wp.array(dtype=float),mx:wp.array(dtype=float),lay:wp.array(dtype=int),bv:wp.array(dtype=wp.vec3),dt:float,mu:float):
    k=wp.tid()
    if im[k]==0.0: return
    if x[k][2]<-0.012 :  # AIR
        gx=x[k]; s0=gx-xp[k]; x[k]=wp.vec3(gx[0]-s0[0]*0.35,gx[1]-s0[1]*0.35,-0.012)
    if hf[k]<0: return
    f=bf[hf[k]]; u=hb[k][0]; w=hb[k][1]; r=1.0-u-w; me=wp.mesh_get(m); p=me.points[f[0]]*u+me.points[f[1]]*w+me.points[f[2]]*r
    nn=wp.normalize(wp.cross(me.points[f[1]]-me.points[f[0]],me.points[f[2]]-me.points[f[0]])); d=x[k]-p; h=wp.dot(d,nn)
    if h<-0.09: return
    lat=wp.length(d-nn*h)
    if lat>0.03: return
    T=tb[f[0]]*u+tb[f[1]]*w+tb[f[2]]*r
    if lay[k]==0: T=T+0.004
    if lay[k]==1: T=t1[f[0]]*u+t1[f[1]]*w+t1[f[2]]*r
    vb=(bv[f[0]]*u+bv[f[1]]*w+bv[f[2]]*r)*dt; pen=T-h; touch=0.0
    if pen>0.0: x[k]=x[k]+nn*wp.min(pen,0.004); touch=wp.min(pen,0.003)
    elif pen>-0.003 and lay[k]<1: x[k]=x[k]+nn*(pen*0.04); touch=0.0004
    if lay[k]==0:
        M=mx[f[0]]*u+mx[f[1]]*w+mx[f[2]]*r
        if h>M: x[k]=x[k]-nn*wp.min(h-M,0.0025)
    if lay[k]==-1 and h>0.007: x[k]=x[k]-nn*wp.min(h-0.007,0.0015)
    if touch>0.0:
        s=x[k]-xp[k]-vb; s=s-nn*wp.dot(s,nn); sl=wp.length(s)+1e-9; x[k]=x[k]-s*wp.min(1.0,mu*touch/sl)
@wp.kernel
def squeeze(m:wp.uint64,x:wp.array(dtype=wp.vec3),im:wp.array(dtype=float),lay:wp.array(dtype=int),bf:wp.array(dtype=wp.vec3i),mx:wp.array(dtype=float),out:wp.array(dtype=wp.vec3)):
    k=wp.tid(); out[k]=x[k]
    if lay[k]!=0 or im[k]==0.0: return
    q=wp.mesh_query_point_sign_normal(m,x[k],0.2)
    if not q.result: return
    f=bf[q.face]; r=1.0-q.u-q.v; p=wp.mesh_eval_position(m,q.face,q.u,q.v); d=x[k]-p; h=wp.length(d)
    if q.sign<0.0 or h<1e-5: return
    M=mx[f[0]]*q.u+mx[f[1]]*q.v+mx[f[2]]*r; a=0.55*M
    if h>a: out[k]=p+d*((a+(M-a)*(1.0-wp.exp(-(h-a)/(M-a))))/h)
@wp.kernel
def capsule(x:wp.array(dtype=wp.vec3),xp:wp.array(dtype=wp.vec3),im:wp.array(dtype=float),lay:wp.array(dtype=int),a:wp.vec3,b:wp.vec3,r:float,sh:wp.vec3):
    k=wp.tid()
    if im[k]==0.0 or lay[k]<1: return
    ab=b-a; u=wp.clamp(wp.dot(x[k]-a,ab)/wp.dot(ab,ab),0.0,1.0); d=x[k]-(a+ab*u); l=wp.length(d)
    if l<r and l>1e-6:
        x[k]=x[k]+d*(wp.min(r-l,0.003)/l); s=x[k]-xp[k]-sh; x[k]=x[k]-s*0.25
@wp.kernel
def floor(x:wp.array(dtype=wp.vec3),xp:wp.array(dtype=wp.vec3),im:wp.array(dtype=float),lay:wp.array(dtype=int),z0:float,sh:wp.vec3):
    k=wp.tid(); z=z0+0.004*float(lay[k])
    if im[k]==0.0 or x[k][2]>=z: return
    s=x[k]-xp[k]-sh; x[k]=wp.vec3(x[k][0]-s[0]*0.7,x[k][1]-s[1]*0.7,z)
@wp.kernel
def selfc(g:wp.uint64,x:wp.array(dtype=wp.vec3),xp:wp.array(dtype=wp.vec3),im:wp.array(dtype=float),uv:wp.array(dtype=wp.vec2),pid:wp.array(dtype=int),th:float,dl:wp.array(dtype=wp.vec3)):
    i=wp.hash_grid_point_id(g,wp.tid()); 
    if im[i]==0.0:
        dl[i]=wp.vec3(0.0,0.0,0.0)
        return
    p=x[i]; a=wp.vec3(0.0,0.0,0.0); c=float(0.0); q=wp.hash_grid_query(g,p,th); j=int(0)
    while wp.hash_grid_query_next(q,j):
        if j==i: continue
        d=p-x[j]; l=wp.length(d)
        if l>=th or l<1e-7: continue
        if pid[i]==pid[j] and (pid[i]==0 or wp.length(uv[i]-uv[j])<th*2.2): continue
        s=0.5
        if im[j]==0.0: s=1.0
        a+=d*(s*(th-l)/l); rel=(p-xp[i])-(x[j]-xp[j]); a-=rel*0.12; c+=1.0
    if c>0.0: a=a*(1.0/wp.max(1.0,c*0.55))
    dl[i]=a
@wp.kernel
def add(x:wp.array(dtype=wp.vec3),dl:wp.array(dtype=wp.vec3)):
    x[wp.tid()]=x[wp.tid()]+dl[wp.tid()]
@wp.kernel
def vel(x:wp.array(dtype=wp.vec3),xp:wp.array(dtype=wp.vec3),v:wp.array(dtype=wp.vec3),im:wp.array(dtype=float),dt:float,vm:float,ref:wp.vec3):
    k=wp.tid(); u=(x[k]-xp[k])/dt-ref; l=wp.length(u)
    if l>vm: u=u*(vm/l); 
    v[k]=u+ref
@wp.kernel
def bvelk(a:wp.array(dtype=wp.vec3),b:wp.array(dtype=wp.vec3),o:wp.array(dtype=wp.vec3),dt:float):
    k=wp.tid(); o[k]=(a[k]-b[k])/dt
# ---------- timeline: blend(t) = rest->pose, off(t) = travel along the facing direction
BLEND_END=.72
sm=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1))
if PO=='STANCE':
    t_key=1.9; blend=lambda t:sm(t/.75); offx=lambda t:0.; wind=lambda t:WND*(1.1+.55*np.sin(t*3.1)+.35*np.sin(t*7.7+1))*sm((t-.8)/.4); keys=[round(.1*i,2) for i in range(16)]; damp=lambda t:.6 if t<1.5 else 1.0
elif PO=='CLASH':
    t_key=1.35; V0=SPD*1.25; ta=.95
    def offx(t):
        if t<ta: return -fw*V0*(t_key-ta-.05)
        if t<ta+.1: return -fw*V0*(t_key-ta-.05-.5*((t-ta)**2)/.1)
        return -V0*(t_key-t)*(1 if t<t_key else .6)
    blend=lambda t:sm(t/.7); wind=lambda t:(WND+np.array([0,0,.8])-UU*.6)*sm((t-.9)/.2); keys=[-.10,-.05,0,.05,.10]; damp=lambda t:.6
else:
    t_key=1.11; V0=4.0; ta=.8
    def offx(t):
        if t<ta: return -fw*V0*(.33-.05)
        if t<ta+.1: return -fw*V0*(.33-.05-.5*((t-ta)**2)/.1)
        tt=t-ta; 
        return -fw*V0*max(0,.33-tt) if tt<.33 else 0.
    blend=lambda t:sm(t/.7); wind=lambda t:np.array([-fw*(6*sm((t-.8)/.15)*(1-sm((t-1.08)/.16))+.8),.4,.8*(1-sm((t-1.08)/.16))]); keys=list(np.arange(0,30)/24)+list(np.arange(30,72.1,2.)/24); damp=lambda t:.5
sy=np.array(pj['saya'],float).reshape(4,4); SA=sy[:3,3]; SB=SA+sy[:3,1]*.74
if TRK:
    ib=bones.index('pelvis'); offx=lambda t:0.; blend=lambda t:sm(t/.75)
    def body_at(t):
        tau=t-t_key
        if tau<=TT[0]: return skin(float(blend(t)))
        k=min(len(TT)-2,int((tau-TT[0])/(TT[1]-TT[0]))); u=(tau-TT[k])/(TT[k+1]-TT[k]); return SK[k]*(1-u)+SK[k+1]*u
    pel=lambda t:(lambda S:(S[ib]@np.append(head[ib],1))[:3])(body_at(t)); saya=lambda t:(lambda A:((A@np.append(SA,1))[:3],(A@np.append(SB,1))[:3]))(body_at(t)[ib]@np.linalg.inv(S10[ib]))
SUB=1200; dt=1/SUB; tend=t_key+keys[-1]; steps=int(round(tend*SUB)); kst={int(round((t_key+k)*SUB)):i for i,k in enumerate(keys)}; OUT=[]
t0=time.time(); al={'st':0.0,'sh':.8,'be':1.5,'lr':0.0,'b4':E('B4',14.),'b8':E('B8',45.)}; md={'st':0,'sh':0,'be':2,'lr':1,'b4':2,'b8':2}
rngv=np.random.default_rng(1)
for s in range(steps+1):
    t=s*dt; o=offx(t); S=body_at(t) if TRK else skin(float(blend(t)),tuple(UU*o)); M=wp.array(S.astype(np.float32),dtype=wp.mat44,device=DEV)
    vref=(offx(t+dt)-o)/dt; rv=(pel(t+dt)-pel(t))/dt if TRK and t>t_key+TT[0] else UU*vref; ref=wp.vec3(*[float(q) for q in rv]); sa,sb=saya(t) if TRK else (SA+UU*o,SB+UU*o)
    wp.copy(bold,mesh.points); wp.launch(lbs,nv,[br,bi,bwa,M,mesh.points,im,0],device=DEV)
    if s==0:
        wp.copy(bold,mesh.points)
        # carry the garment to where the body starts
        wp.launch(lbs,n,[pr,wa(np.full((n,4),bones.index('root'),np.int32),wp.vec4i),wa(np.full((n,4),.25,np.float32),wp.vec4),M,x,im,0],device=DEV)
    if t>.45 and s%60==0 and t<1.0:
        k_=float(sm((t-.45)/.4)); t1=wa(((1-k_)*thick1+k_*thickP).astype(np.float32)); mx=wa(((1-k_)*maxd+k_*maxdP).astype(np.float32))
    wp.launch(bvelk,nv,[mesh.points,bold,bvel,dt],device=DEV)
    if s%4==0: mesh.refit(); wp.launch(query,n,[mesh.id,x,hitf,hitb],device=DEV)
    if s%4==0: nrm.zero_(); wp.launch(tnorm,len(tri),[x,tria,nrm],device=DEV)
    w=wind(t); wp.launch(predict,n,[x,v,xp,im,nrm,uva,dt,wp.vec3(*[float(a) for a in w]),float(damp(t)),t,E('CD',1.25),ref,layer,E('TU',1.0 if PO=='CLASH' else .8)],device=DEV)
    wp.launch(lbs,n,[pr,pi_,pwa,M,x,im,1],device=DEV)
    for kind,c,L in groups: 
        wp.launch(dist,len(c),[x,im,c,L,md[kind],al[kind]],device=DEV)
    if s%2==0:
        grid.build(x,TH); 
    if t>.05: wp.launch(selfc,n,[grid.id,x,xp,im,uva,pida,TH,dl],device=DEV); wp.launch(add,n,[x,dl],device=DEV)
    wp.launch(body,n,[mesh.id,x,xp,im,hitf,hitb,bti,tb,t1,mx,layer,bvel,dt,1.2],device=DEV)
    if t>.72: wp.launch(capsule,n,[x,xp,im,layer,wp.vec3(*[float(q) for q in sa]),wp.vec3(*[float(q) for q in sb]),.024,wp.vec3(*[float(q) for q in rv*dt])],device=DEV)
    if t>.2: wp.launch(floor,n,[x,xp,im,layer,.012,wp.vec3(*[float(q) for q in (UU*vref*dt if not TRK else np.zeros(3))])],device=DEV)
    wp.launch(vel,n,[x,xp,v,im,dt,6.5 if t<t_key else 9.,ref],device=DEV)
    if s in kst: mesh.refit(); wp.launch(squeeze,n,[mesh.id,x,im,layer,bti,mx,dl],device=DEV); OUT.append(dl.numpy()-(UU*o).astype(np.float32))
    if s%600==0: xx=x.numpy(); print(f't={t:.2f} wall {time.time()-t0:.0f}s nan {np.isnan(xx).sum()} z {xx[:,2].min():.2f}',flush=True)
OUT=np.array(OUT); I=np.concatenate([p.cons['st']+o_ for p,o_ in zip(P,off)]); L=np.concatenate([p.rl['st'] for p in P]); K0=keys.index(0); e=np.linalg.norm(OUT[K0][I[:,0]]-OUT[K0][I[:,1]],axis=1)/L; print('stretch pct 50/99/100',np.percentile(e,[50,99,100]))
edges=[]
np.savez(f'work/POSE/cloth/data/sim_{KEY}{TAG}.npz',X=OUT,Q=Q,QUV=QUV,QP=QP,UV=UV,pid=pid,names=np.array([p.name for p in P]),keys=np.array(keys),edge=np.concatenate([np.zeros((0,2),int)]+[p.edge+o_ for p,o_ in zip(P,off) if hasattr(p,'edge')]),h=H)
print('done',time.time()-t0)

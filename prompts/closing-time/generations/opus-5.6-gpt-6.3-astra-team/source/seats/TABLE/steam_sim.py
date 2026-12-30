"""Steam over the cup: buoyant 3D flow on a grid (MacCormack, spectral projection) carrying tracer particles shed from a thin
layer on the coffee. Particles are projected through the film camera onto an upright card through the cup axis, and the
lowest centimetre onto a disc just above the coffee. Origin = centre of the coffee surface, metres, +X to the camera.
  python steam_sim.py out=work/steam_a f0=1065 f1=1440 alive=3.0 [seed=1] [warm=4.0]"""
import os; os.environ['KMP_DUPLICATE_LIB_OK']='TRUE'
import sys,time,math,numpy as np,torch,scipy.fft as sf
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/../../common'); import ct
a=dict(f0='1065',f1='1440',alive='3.0',seed='1',warm='4.0',out='work/steam_a',thr='4',b='0.60'); a.update(x.split('=',1) for x in sys.argv[1:])
torch.set_num_threads(int(a['thr'])); torch.set_grad_enabled(False); W=int(a['thr']); gen=torch.Generator().manual_seed(int(a['seed'])); rng=np.random.default_rng(int(a['seed']))
F0,F1=int(a['f0']),int(a['f1']); OUT=os.path.join(HERE,a['out']); os.makedirs(OUT,exist_ok=True)
dx=.0035; NX,NY,NZ=48,48,112; FL=4                                   # FL cells of floor
LO=torch.tensor([-(NX/2)*dx,-(NY/2)*dx,-FL*dx]); SZ=torch.tensor([NX*dx,NY*dx,NZ*dx])
gx,gy,gz=torch.meshgrid(torch.arange(NX),torch.arange(NY),torch.arange(NZ),indexing='ij'); P=torch.stack([(gx+.5)*dx+LO[0],(gy+.5)*dx+LO[1],(gz+.5)*dx+LO[2]],-1).float(); R=torch.hypot(P[...,0],P[...,1]); Z=P[...,2]
solid=(Z<0)|((R>.0375)&(R<.0425)&(Z<.007)); src=torch.exp(-((R/.0355)**8))*torch.exp(-(Z/.0035)**2)*(Z>0)
sponge=torch.clamp((Z-.30)/.07,0,1)**2*.30+torch.clamp((torch.maximum(P[...,0].abs(),P[...,1].abs())-.068)/.016,0,1)**2*.10
kx=torch.fft.fftfreq(NX,dx)*2*math.pi; ky=torch.fft.fftfreq(NY,dx)*2*math.pi; kz=torch.fft.rfftfreq(NZ,dx)*2*math.pi; KX,KY,KZ=torch.meshgrid(kx,ky,kz,indexing='ij'); K2=KX**2+KY**2+KZ**2; K2[0,0,0]=1
KN=[k.numpy().astype(np.float32) for k in (KX,KY,KZ)]; K2n=K2.numpy().astype(np.float32)
def norm(p): return ((p-LO)/SZ*2-1)[...,[2,1,0]]
def samp(field,p):
    """field (C,NX,NY,NZ), p (...,3) metres -> (C,...)"""
    s=p.shape[:-1]; g=norm(p).view(1,1,1,-1,3); return torch.nn.functional.grid_sample(field[None],g,mode='bilinear',padding_mode='border',align_corners=False).view(field.shape[0],*s)
def project(u,visc,dt):
    h=[sf.rfftn(u[i].numpy(),workers=W) for i in range(3)]; d=(KN[0]*h[0]+KN[1]*h[1]+KN[2]*h[2])/K2n; e=np.exp(-visc*K2n*dt); return torch.stack([torch.from_numpy(sf.irfftn((h[i]-KN[i]*d)*e,s=(NX,NY,NZ),workers=W).astype(np.float32)) for i in range(3)])
def adv(q,u,dt):
    """MacCormack with a limiter"""
    U=u.permute(1,2,3,0); mid=P-.5*dt*U; b=P-dt*samp(u,mid).permute(1,2,3,0); f=samp(q,b); mid=P+.5*dt*U; fw=P+dt*samp(u,mid).permute(1,2,3,0); r=f+.5*(q-samp(f,fw))
    lo=-torch.nn.functional.max_pool3d(-q[None],3,1,1)[0]; hi=torch.nn.functional.max_pool3d(q[None],3,1,1)[0]; lo=samp(lo,b); hi=samp(hi,b); m=torch.minimum(lo,f); M=torch.maximum(hi,f); return torch.minimum(torch.maximum(r,m),M)
u=torch.zeros(3,NX,NY,NZ); T=(src*.5)[None].clone(); SUB=2; dt=1/24/SUB; B=float(a['b'])
ph=rng.uniform(0,6.28,(6,));
def wind(t):   # the air handler's last breath: a few mm/s to 2 cm/s, slowly turning
    return .013*math.sin(.62*t+ph[0])+.006*math.sin(1.37*t+ph[1]), .015*math.sin(.51*t+ph[2])+.007*math.sin(1.13*t+ph[3])+.004
def hot(t):    # convection cells wander on the surface so the sheets move their roots
    s=0
    for k in range(5): an=ph[k]+t*(.31+.13*k)*(1 if k%2 else -1); rr=.017*(1+.6*math.sin(t*.43+k)); s=s+torch.exp(-(((P[...,0]-rr*math.cos(an))**2+(P[...,1]-rr*math.sin(an))**2)/(.0105)**2))
    return .42+.75*s
rot=None
def step(t):
    global u,T
    q=adv(torch.cat([u,T]),u,dt); u,T=q[:3],q[3:]; T=T*(1-.10*dt)*(1-sponge); T=torch.maximum(T,(src*hot(t))[None].clamp(max=1.25))
    u[2]+=dt*B*9.8*.135*T[0]; wx,wy=wind(t); w=torch.clamp(Z/.05,0,1); u[0]+=(wx*w-u[0])*.6*dt; u[1]+=(wy*w-u[1])*.6*dt
    # small kicks at the lip keep the sheets from standing still
    n=torch.randn(3,NX//4,NY//4,NZ//4,generator=gen); n=torch.nn.functional.interpolate(n[None],size=(NX,NY,NZ),mode='trilinear')[0]; u=u+n*.0115*math.sqrt(dt*24)*torch.exp(-((R/.05)**4))*torch.exp(-((Z-.02)/.05)**2)
    u=u*(1-sponge); u[:,solid]=0; u=project(u,2.2e-5,dt); u[:,solid]=0
NP=int(float(a['alive'])*1e6); LIFE=3.3; per=int(NP/(LIFE*24)); X=torch.zeros(0,3); age=torch.zeros(0); wt=torch.zeros(0)
def cn(x,y,t):  # patchy film on the coffee, so sheets have edges
    s=0
    for k in range(7): an=ph[k%6]+k*2.1; f=70+34*k; s=s+torch.sin(f*(x*math.cos(an)+y*math.sin(an))+ph[(k+2)%6]+t*(.7+.35*k)*(1 if k%2 else -1))/(1+.25*k)
    return torch.clamp(.35+.42*s,0,1.6)
def emit(t):
    global X,age,wt
    r=.0372*torch.sqrt(torch.rand(per,generator=gen)); th=6.28318*torch.rand(per,generator=gen); x,y=r*torch.cos(th),r*torch.sin(th); z=.0004+.0021*torch.rand(per,generator=gen)
    X=torch.cat([X,torch.stack([x,y,z],-1)]); age=torch.cat([age,torch.rand(per,generator=gen)/24]); wt=torch.cat([wt,cn(x,y,t)])
def move(n=2):
    global X,age,wt
    h=1/24/n
    for _ in range(n):
        v=samp(u,X).T; v2=samp(u,X+.5*h*v).T; X=X+h*v2; X[:,2].clamp_(min=.0003)
    X=X+torch.randn(X.shape,generator=gen)*.00016; age=age+1/24; k=(age<LIFE)&(X[:,2]<.33); X,age,wt=X[k],age[k],wt[k]
CC=np.array([ct.CUP[0]+.0045*.0825,ct.CUP[1]-.003*.0825,ct.CUP[2]+.0825])
def cam(fr):
    c=ct.load('camera.json')
    if c: q=np.array(c['frames'][fr-c['frames'][0]['f']]['pos'])
    else: q=np.array(ct.cam_rough(fr)[0])
    return q-CC
CW,CH,PXM=640,896,.17/640                                          # card 170 mm wide, 238 mm tall, 0.27 mm per pixel. bottom = coffee surface
DN,DM=256,.080/256
def splat(ix,iy,w,h,wd):
    x0=torch.floor(ix); y0=torch.floor(iy); fx,fy=ix-x0,iy-y0; x0=x0.long(); y0=y0.long(); im=torch.zeros((h+2)*(wd+2)); ok=(x0>=0)&(x0<wd)&(y0>=0)&(y0<h); x0,y0,fx,fy,w=x0[ok],y0[ok],fx[ok],fy[ok],w[ok]; b=y0*(wd+2)+x0
    for d,k in ((0,(1-fx)*(1-fy)),(1,fx*(1-fy)),(wd+2,(1-fx)*fy),(wd+3,fx*fy)): im.index_add_(0,b+d,w*k)
    return im.view(h+2,wd+2)[:h,:wd]
def blur(im,s):
    n=int(math.ceil(s*3)); k=torch.exp(-(torch.arange(-n,n+1).float()/s)**2/2); k/=k.sum(); im=torch.nn.functional.conv2d(im[None,None],k.view(1,1,1,-1),padding=(0,n)); return torch.nn.functional.conv2d(im,k.view(1,1,-1,1),padding=(n,0))[0,0]
def shoot(fr):
    C=cam(fr); az=math.atan2(C[1],C[0]); ca,sa=math.cos(az),math.sin(az); D=math.hypot(C[0],C[1]); h=C[2]; card=torch.zeros(CH,CW); disc=torch.zeros(DN,DN)
    z=X[:,2]; fade=(1-torch.exp(-age/.10))*torch.exp(-(age/1.85)**2.0)*torch.clamp((.250-z)/.15,0,1); w=wt*fade; v=samp(u,X).T
    for j,o in enumerate((-.33,0,.33)):                               # 180 degree shutter, three taps
        Q=X+v*(o/48); dep=Q[:,0]*ca+Q[:,1]*sa; lat=-Q[:,0]*sa+Q[:,1]*ca; s=D/torch.clamp(D-dep,min=.02); px=lat*s; pz=h+(Q[:,2]-h)*s
        hi=torch.clamp((Q[:,2]-.004)/.008,0,1)
        for lo,up,sg in ((0,.35,1.15),(.35,.8,1.5),(.8,1.4,2.1),(1.4,9,3.0)):
            m=(age>=lo)&(age<up); card+=blur(splat(px[m]/PXM+CW/2,pz[m]/PXM,(w*hi)[m]*s[m]**-2*0+(w*hi)[m],CH,CW),sg)
        m=Q[:,2]<.012; disc+=blur(splat(Q[m,0]/DM+DN/2,Q[m,1]/DM+DN/2,(wt*(1-hi))[m]*(1-torch.exp(-age[m]/.06)),DN,DN),1.6)
    n=NP/3e6; np.savez_compressed(f'{OUT}/s{fr:04d}.npz',card=(card/3/n).numpy().astype(np.float16),disc=(disc/3/n).numpy().astype(np.float16),az=az)
t=-float(a['warm']); t0=time.time(); fr=F0-int(float(a['warm'])*24);
while fr<=F1:
    tf=(fr-F0)/24
    for s in range(SUB): step(tf+s*dt)
    if fr>=F0-80: emit(tf); move()
    if fr>=F0 and (a.get('every') is None or (fr-F0)%int(a['every'])==0): shoot(fr)
    if fr%12==0: print(fr,len(X),f'{time.time()-t0:.0f}s vmax {u.abs().max():.3f} mean_w(5cm) {u[2][R[:,:,0]<.02][:,FL+17].mean():.3f}',flush=True)
    fr+=1
print('DONE',time.time()-t0)

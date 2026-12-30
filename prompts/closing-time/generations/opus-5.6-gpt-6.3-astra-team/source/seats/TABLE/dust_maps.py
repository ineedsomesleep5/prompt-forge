"""Hero tabletop: dust thickness (16 bit, 0..2.55 mm), what was wiped, wet ring, and the laminate print. 0.76 m square, 4 px/mm.
Table frame: x to the film camera (+X), y to the picture's right (+Y), origin = tabletop centre = cup foot."""
import numpy as np, os, cv2
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
PAR=dict(mean=.77,big=.070,mid=.045,small=.018,lo=.40,hi=.93,edge=46,old=.46,dust=(.206,.208,.203),lamgain=(.74,.76,.76),r0=.36,r1=.93)      # the knobs
H=os.path.dirname(os.path.abspath(__file__)); N=3040; S=760.0; PX=N/S
def fb(lam,seed,oct=3,g=.5):
    """smooth noise with feature size lam mm, unit std, made at a cheap resolution"""
    out=np.zeros((N,N),np.float32); a=1
    for o in range(oct):
        l=lam/2**o; n=int(np.clip(S/l*4,8,N)); z=np.random.default_rng(seed+o*17).standard_normal((n,n)).astype(np.float32); z=gaussian_filter(z,1.3); z/=z.std(); out+=a*cv2.resize(z,(N,N),interpolation=cv2.INTER_CUBIC); a*=g
    return out/out.std()
c=(np.arange(N)+.5)/PX-S/2; X,Y=np.meshgrid(c,c)        # X = column, Y = row (row 0 = -y). mm
T=.40+.018*fb(120,1)+.008*fb(22,2)            # thin and nearly level: all relief is at the places where someone touched it
edge=S/2-np.maximum(np.abs(X),np.abs(Y)); T*=.5+.5*np.clip(edge/9,0,1)**.6   # thins toward the rim, draughts take it
def crater(x,y,r,d):
    global T
    q=np.hypot(X-x,Y-y)/r; th=np.arctan2(Y-y,X-x); q=q*(1+.10*np.sin(3*th+x)+.07*np.sin(7*th+y)); T=T*(1-d*np.exp(-(q/.78)**4))+.05*np.exp(-((q-1.05)/.16)**2)
for k,(x,y,r,d) in enumerate(((-250,215,11,.95),(-236,228,4,.8),(-262,196,3,.8),(-205,-262,9,.9),(-214,-249,3.2,.8),(172,268,8,.9),(290,-300,10,.9),(-120,250,2.6,.7),(-318,40,5,.85))): crater(x,y,r,d)
# insect track: two rows of pin pricks wandering across the far left
tt=np.linspace(0,1,150); tx=-345+300*tt+10*np.sin(tt*9); ty=-170-90*tt+26*np.sin(tt*5+1)
for i in range(len(tt)-1):
    d=np.array([tx[i+1]-tx[i],ty[i+1]-ty[i]]); d/=np.hypot(*d); s=1 if i%2 else -1; px,py=tx[i]-d[1]*1.5*s,ty[i]+d[0]*1.5*s
    a,b=int((px+S/2)*PX),int((py+S/2)*PX); sl=(slice(max(b-6,0),b+7),slice(max(a-6,0),a+7)); T[sl]*=1-.75*np.exp(-((X[sl]-px)**2+(Y[sl]-py)**2)/.35)
wipe=np.zeros_like(T)
# sleeve smear: a forearm slid from the seat side in toward the cup and lifted
def smear(P,w0,w1,strength,seed):
    global T,wipe
    u=np.linspace(0,1,260)[:,None]; P=np.array(P,float); C=(1-u)**3*P[0]+3*u*(1-u)**2*P[1]+3*u*u*(1-u)*P[2]+u**3*P[3]
    n=N//4; cc=(np.arange(n)+.5)/(PX/4)-S/2; xx,yy=np.meshgrid(cc,cc); d,i=cKDTree(C).query(np.stack([xx,yy],-1).reshape(-1,2),workers=2); i=i.reshape(n,n); d=d.reshape(n,n)
    tg=np.gradient(C,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); sd=(xx-C[i,0])*-tg[i,1]+(yy-C[i,1])*tg[i,0]
    along=(xx-C[i,0])*tg[i,0]+(yy-C[i,1])*tg[i,1]; past=np.hypot(sd,along)>np.abs(sd)+1.0
    U=cv2.resize((i/259).astype(np.float32),(N,N)); D=cv2.resize(sd.astype(np.float32),(N,N)); dist=cv2.resize(d.astype(np.float32),(N,N))
    W=w0+(w1-w0)*U; r=np.random.default_rng(seed); k=np.linspace(-1,1,900); st=gaussian_filter(r.standard_normal(900),2.2); st=st/st.std(); st2=gaussian_filter(r.standard_normal(900),12); st2/=st2.std()
    wob=.10*np.interp(U,np.linspace(0,1,60),gaussian_filter(r.standard_normal(60),2)*2)
    q=dist/W*(1+wob); streak=np.interp(np.clip(D/W,-1,1),k,st); s2=np.interp(np.clip(D/W,-1,1),k,st2)
    core=np.clip((1.16-q)/.62+.05*s2,0,1); core=core*core*(3-2*core); lift=np.clip((1.0-U)/.13+.10*s2*np.clip((U-.8)*8,0,1),0,1); core*=lift*lift*(3-2*lift)      # soft on both sides, fades over the last 6 cm where the sleeve lifted
    left=np.clip(.128+.011*streak+.014*s2+.012*fb(30,seed+9,2),.07,.22)      # a film stays: laminate at about 45-50 %, faint streaks along the way
    T=T*(1-core*strength)+left*core*strength
    ridge=np.exp(-((q-1.03)/(1.8/W))**2)*np.clip(.18+.55*U+.10*fb(4,seed+3,2),0,1)*np.clip((1.0-U)*8,0,1); T+=ridge*.06
    e0=C[-1]; t0=tg[-1]; al=(X-e0[0])*t0[0]+(Y-e0[1])*t0[1]; la=(X-e0[0])*-t0[1]+(Y-e0[1])*t0[0]; bow=al+.012*la*la+1.5*fb(9,seed+4,2)-1.0   # the little bank of rolled-up dust where the sleeve stopped
    T+=np.exp(-(bow/1.9)**2)*np.exp(-(la/(w1*.86))**6)*.0
    wipe=np.maximum(wipe,core)
smear([(372,300),(170,305),(-10,262),(-146,146)],25,16,1.0,31)      # one swipe, from the seat to just beside the ring
# where the cup stood first: only its foot touches, so the dust inside the ring is whole
def ring(x,y,r,w,soft,k):
    global T,wipe
    th=np.arctan2(Y-y,X-x); rr=np.hypot(X-x,Y-y); ww=w*(1+.22*np.sin(2*th+.6)+.12*np.sin(5*th)); q=np.abs(rr-r)/ww
    m=np.clip((1.25-q)*ww/soft,0,1); m=m*m*(3-2*m); T=T*(1-m*k)+.09*np.exp(-((rr-r-ww*1.7)/1.1)**2)*k*(.6+.4*np.sin(3*th+1))+.06*np.exp(-((rr-r+ww*1.7)/1.0)**2)*k; wipe=np.maximum(wipe,m*k); return th,rr
RX,RY=-86.0,98.0
th,rr=ring(RX,RY,27.3,2.0,1.1,1.0)
a=(th-np.radians(200)+np.pi)%(2*np.pi)-np.pi; arc=np.clip((1.15-np.abs(a))*3,0,1); nn=fb(14,71,2)
wet=np.clip((1-np.abs(rr-27.3-.4*nn)/np.clip(1.35+.5*nn,.35,None))*2.2,0,1)*np.clip(arc,0,1)*(np.abs(rr-27.3)<5)      # the width may not go negative: that made false drops all over the table
for x,y,r in ((RX+41,RY-13,2.3),(RX+44.6,RY-9.4,.9),(-8,-61,1.5)):   # two drops beside it, one near the cup
    q=np.hypot(X-x,(Y-y)*.92)/r; wet=np.maximum(wet,np.clip((1-q)*r*1.6,0,1)); T=T*(1-np.clip((1.25-q)*2,0,1))+.05*np.exp(-((q-1.45)/.22)**2)
# the cup stands here now: dust squeezed out in a thin welt round the foot
r0=np.hypot(X,Y); T=T*np.clip((r0-28.6)/1.6,0,1)**.7+.07*np.exp(-((r0-31.4)/1.3)**2)*(1+.4*nn)*(r0>28)
T=np.clip(T,0,2.5)
O=H+'/tex/'; cv2.imwrite(O+'hero_dust.png',(T/2.55*65535).astype(np.uint16)[::-1]); np.save(H+'/work/hero_T.npy',T.astype(np.float32)); np.save(H+'/work/hero_wipe.npy',wipe.astype(np.float32))
m=np.zeros((N//2,N//2,3),np.uint8); m[...,2]=(cv2.resize(wet.astype(np.float32),(N//2,N//2),interpolation=cv2.INTER_AREA)*255); m[...,1]=(cv2.resize(wipe.astype(np.float32),(N//2,N//2),interpolation=cv2.INTER_AREA)*255); cv2.imwrite(O+'hero_mask.png',m[::-1])
# ------------ what the eye sees: opacity of the dust, base colour, roughness. All baked, so that film_view.py can judge it without Blender
L=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); SR=lambda x:np.where(x<=.0031308,12.92*x,1.055*np.clip(x,1e-9,None)**(1/2.4)-.055)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
n1,n2,n3,n4=fb(170,201,2),fb(62,205,3),fb(20,209,3),fb(1.1,213,2)
cr=45.0; qx,qy=np.abs(X)-(S/2-cr),np.abs(Y)-(S/2-cr); ed=cr-np.hypot(np.maximum(qx,0),np.maximum(qy,0))-np.minimum(np.maximum(qx,qy),0)
base=np.clip(PAR['mean']+PAR['big']*n1+PAR['mid']*n2+PAR['small']*n3,PAR['lo'],PAR['hi']);
# old sleeve and cloth marks, dusted over again since: broad, soft, human arcs instead of clouds
cc=(np.arange(380)+.5)*2-S/2; gx,gy=np.meshgrid(cc,cc); om=np.zeros((380,380),np.float32); t0=np.linspace(0,1,120)
for (a,b,d),w,k in ((((-330,-250),(-60,-150),(-190,20)),46,1.0),(((-300,40),(-120,150),(120,20)),40,.8),(((330,-40),(140,-190),(-40,-330)),52,.9),(((-340,330),(-220,150),(-330,-60)),36,.8)):
    p=np.array([(1-u)**2*np.array(a)+2*u*(1-u)*np.array(b)+u*u*np.array(d) for u in t0]); dd,ii=cKDTree(p).query(np.stack([gx,gy],-1).reshape(-1,2)); om=np.maximum(om,(k*(1-ss(.35,1.15,dd/w))*(1-.6*np.abs(ii/60-1)**3)).reshape(380,380))
base=base*(1-PAR['old']*cv2.resize(gaussian_filter(om,3).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)*(1+.12*n3)); base*=.10+.90*ss(4,PAR['edge'],ed+8*n2+3*n3)
cover=base*np.clip(T/.34,0,1)**.8+np.clip((T-.47)*1.7,0,.35)*(1-wet); cover=np.clip(cover+.035*n4*base,0,1)
lam=L(cv2.imread(H+'/tex/laminate_hero.jpg')[::-1,:,::-1].astype(np.float32)/255); lam=lam*np.array(PAR['lamgain'],np.float32)
rg=np.random.default_rng(8); sp=np.zeros((N,N),np.float32)                          # single specks: pale skin and plaster, a few dark grains
for k in range(7000): p=rg.uniform(0,N,2).astype(int); cv2.circle(sp,(int(p[0]),int(p[1])),int(rg.integers(0,2)),float(rg.choice([.55,.35,-.5],p=[.3,.5,.2])),-1,cv2.LINE_AA)
dust=np.array(PAR['dust'],np.float32)*(1+.05*n3+.05*n4)[...,None]; dust=dust*(1+sp*np.clip(cover*1.4,0,1))[...,None]
col=lam*(1-cover[...,None])+dust*cover[...,None]; rough=PAR['r0']+(PAR['r1']-PAR['r0'])*ss(.12,.80,cover); rough-=.16*wipe*(cover>.2)
cv2.imwrite(O+'hero_col.png',(np.clip(SR(col),0,1)*255+.5).astype(np.uint8)[::-1,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,2])
q=np.zeros((N,N,3),np.uint8); q[...,2]=(rough*255+.5).astype(np.uint8); q[...,1]=(cover*255+.5).astype(np.uint8); q[...,0]=(wet*255).astype(np.uint8); cv2.imwrite(O+'hero_rs.png',q[::-1],[cv2.IMWRITE_PNG_COMPRESSION,2])
v=lambda z:cv2.resize(z,(900,900),interpolation=cv2.INTER_AREA); cv2.imwrite(H+'/work/dust_preview.png',np.hstack([v(cv2.imread(O+'hero_col.png')),cv2.cvtColor(v((cover[::-1]*255).astype(np.uint8)),cv2.COLOR_GRAY2BGR)]))
k=lambda m:[round(float(z)) for z in SR(col[m].mean(0))*255]; mid=np.hypot(X+60,Y-60)<190; print('T',T.min(),T.max(),'cover mean near cup %.2f'%cover[mid].mean(),'colour near cup sRGB',k(mid),'swipe',k(wipe>.9))

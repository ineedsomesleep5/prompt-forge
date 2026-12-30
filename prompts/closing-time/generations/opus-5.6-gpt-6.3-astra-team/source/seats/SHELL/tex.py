"""SHELL textures, all generated here. python tex.py [name ...]"""
import sys, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ni
T=r"{{FOLDER}}/seats/SHELL/tex/"; rng=np.random.default_rng(7)
def save(n,a): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(T+n); print(n,a.shape,flush=True)
def fbm(h,w,oct=5,base=4,rough=.55,seed=0,wrap=True):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); a=1.;t=0
    for i in range(oct):
        n=base*2**i; ny=max(2,int(round(n*h/w))) if h<=w else n; nx=n if h<=w else max(2,int(round(n*w/h)))
        if nx>=w or ny>=h: break
        g=r.random((ny,nx)).astype(np.float32); z=ni.zoom(np.pad(g,3,mode="wrap"),(h/ny,w/nx),order=3,mode="grid-wrap",grid_mode=True)
        py,px=int(3*h/ny),int(3*w/nx); z=z[py:py+h,px:px+w]; o+=a*z; t+=a; a*=rough
    return o/t
def norm(a,lo=1,hi=99): p,q=np.percentile(a,(lo,hi)); return np.clip((a-p)/(q-p),0,1)

def terrazzo():
    """1.2 m seamless. R chip coverage (0 cement), G chip tone (which stone), B fine grain/pits"""
    S=2048; mm=S/1200; ss=2; W=S*ss; k=mm*ss
    im=Image.new("RGB",(W,W),(0,128,0)); d=ImageDraw.Draw(im); cell=14*k; grid={}
    def ok(x,y,r):
        cx,cy=int(x//cell),int(y//cell); n=int(W//cell)+1
        for i in range(-1,2):
            for j in range(-1,2):
                for (a,b,q) in grid.get(((cx+i)%n,(cy+j)%n),()):
                    dx=abs(a-x);dy=abs(b-y);dx=min(dx,W-dx);dy=min(dy,W-dy)
                    if dx*dx+dy*dy<(r+q)**2*.86: return False
        return True
    cnt=0
    for lo,hi,tries in ((9,14,1500),(7,10,5200),(5,7.5,14000),(3.2,5.2,26000),(2.0,3.2,24000)):
        for _ in range(tries):
            r=rng.uniform(lo,hi)/2*k; x,y=rng.random(2)*W
            if not ok(x,y,r): continue
            grid.setdefault((int(x//cell),int(y//cell)),[]).append((x,y,r)); cnt+=1
            m=rng.integers(4,8); a=np.sort(rng.random(m)*2*math.pi+0)+rng.random()*6; el=rng.uniform(.65,1); th=rng.random()*3.14
            rr=r*rng.uniform(.75,1.12,m); px=rr*np.cos(a); py=rr*np.sin(a)*el; X=px*math.cos(th)-py*math.sin(th); Y=px*math.sin(th)+py*math.cos(th)
            tone=int(rng.random()*255); c=(255,tone,int(rng.random()*255))
            for ox in (-W,0,W):
                for oy in (-W,0,W):
                    if -20*k<x+ox<W+20*k and -20*k<y+oy<W+20*k: d.polygon([(x+ox+u,y+oy+v) for u,v in zip(X,Y)],fill=c)
    print("chips",cnt); im=im.resize((S,S),Image.BOX); a=np.asarray(im).astype(np.float32)/255
    g=rng.random((S,S)).astype(np.float32); g=ni.gaussian_filter(g,.7,mode="wrap"); g=norm(g,.5,99.5); vein=fbm(S,S,6,24,.7,3)
    a[...,2]=np.clip(.5*g+.5*norm(vein),0,1)
    save("terrazzo.png",a)

def tile_acoustic():
    """0.6 m fissured mineral tile, 1024. R height (holes dark), G tint variation"""
    S=1024; b=np.ones((S,S),np.float32); im=Image.new("L",(S*2,S*2),255); d=ImageDraw.Draw(im); r2=np.random.default_rng(3)
    for _ in range(5200): x,y=r2.random(2)*S*2; r=r2.uniform(.8,2.3); d.ellipse((x-r,y-r,x+r,y+r),fill=int(r2.uniform(0,120)))
    for _ in range(900):      # fissures: short worms, mostly one direction
        x,y=r2.random(2)*S*2; a=r2.normal(0,.35)+(3.14 if r2.random()<.5 else 0); L=int(r2.uniform(6,34)); p=[(x,y)]
        for i in range(L): a+=r2.normal(0,.35); x+=math.cos(a)*3; y+=math.sin(a)*3; p.append((x,y))
        w=r2.uniform(2,6);
        for i,(u,v) in enumerate(p): q=w*math.sin(math.pi*(i+.5)/len(p))*r2.uniform(.6,1.1)*.8; d.ellipse((u-q,v-q,u+q,v+q),fill=int(r2.uniform(0,70)))
    h=np.asarray(im.resize((S,S),Image.BOX)).astype(np.float32)/255; h=h*.9+.1*norm(fbm(S,S,6,32,.75,5))
    save("acoustic.png",np.stack([h,norm(fbm(S,S,4,6,.55,6)),h*0],-1))

def stains():
    """4x4 atlas of water stains on one tile each. R brown amount, G ring edge, B dark mould"""
    S=512; A=np.zeros((S*4,S*4,3),np.float32); yy,xx=np.mgrid[0:S,0:S]/S
    for c in range(16):
        n1=fbm(S,S,5,3,.55,100+c); n2=fbm(S,S,6,6,.6,200+c); r3=np.random.default_rng(c+50); acc=np.zeros((S,S),np.float32); ring=acc.copy()
        cx,cy=r3.uniform(.1,.9,2); base=r3.uniform(.18,.62)
        dist=np.hypot(xx-cx,yy-cy)+(n1-.5)*.55+(n2-.5)*.12
        for j in range(r3.integers(2,6)):                 # each wetting dried at another size
            R=base*r3.uniform(.45,1.15); s=R-dist; inside=np.clip(s/.02,0,1); edge=np.exp(-np.clip(s,0,1)/r3.uniform(.01,.03))*inside
            acc=np.maximum(acc,inside*r3.uniform(.15,.4)); ring=np.maximum(ring,edge*r3.uniform(.45,1))
        m=np.clip((norm(n2)-.62)*4,0,1)*np.clip((base*.6-dist)/.1,0,1)*(r3.random()<.5)
        i,j=divmod(c,4); A[i*S:i*S+S,j*S:j*S+S]=np.stack([np.clip(acc+ring*.5,0,1),ring,m],-1)
    save("stains.png",A)

def grime():
    """seamless 2048, generic: R blotches low freq, G streak field (vertical), B fine scratches/speckle. Alpha: cracks"""
    S=1024; a=norm(fbm(S,S,7,3,.6,11)); st=norm(ni.gaussian_filter1d(ni.gaussian_filter1d(np.random.default_rng(1).random((S,S)).astype(np.float32),40,axis=0,mode="wrap"),1.2,axis=1,mode="wrap")+.004*norm(fbm(S,S,4,8,.5,12)))
    sp=norm(ni.gaussian_filter(np.random.default_rng(2).random((S,S)).astype(np.float32),.8,mode="wrap"),1,99.9)**2
    save("grime.png",np.stack([a,st,sp],-1))

def peel():
    """seamless 2048 = 2.4 m of painted plaster: R = paint gone (0/1 soft), G = lifted rim height, B = hairline cracks"""
    S=2048; f=norm(fbm(S,S,8,4,.62,21)); f2=norm(fbm(S,S,6,40,.6,22))
    # plates: voronoi cells flake as units
    r=np.random.default_rng(5); n=5200; p=r.random((n,2))*S; m=np.zeros((S,S),np.int32);
    from scipy.spatial import cKDTree
    P=np.concatenate([p+np.array([i,j])*S for i in (-1,0,1) for j in (-1,0,1)]); t=cKDTree(P); yy,xx=np.mgrid[0:S,0:S]; wob=(fbm(S,S,5,48,.6,23)-.5)*46; wob2=(fbm(S,S,5,48,.6,24)-.5)*46
    dd,ii=t.query(np.stack([(yy+wob).ravel(),(xx+wob2).ravel()],-1),k=2,workers=2); idx=(ii[:,0]%n).reshape(S,S); ed=(dd[:,1]-dd[:,0]).reshape(S,S)
    cy=np.clip(p[:,0].astype(int),0,S-1); cx=np.clip(p[:,1].astype(int),0,S-1); v=f[cy,cx]*.85+.15*r.random(n)
    val=v[idx]; crack=np.exp(-(ed/2.2)**2)*np.clip((val-.25)*3,0,1)
    save("peel.png",np.stack([val,np.clip(1-ed/14,0,1),np.clip(crack,0,1)],-1))

def floorwear():
    """whole ground floor and upper floors, X -21..69, Y -15.5..15.5 at 2 cm. R traffic wear, G tone drift, B heel marks & scuffs"""
    x0,x1,y0,y1=-21,42,-9.4,9.4; px=.0164; W=int((x1-x0)/px); H=int((y1-y0)/px); W=3840; H=1146
    X=np.linspace(x0,x1,W)[None,:]; Y=np.linspace(y0,y1,H)[:,None]; n=fbm(H,W,6,10,.55,31); n2=fbm(H,W,7,40,.6,32)
    path=np.zeros((H,W),np.float32)
    for yy0,w,a in ((-2.3,1.0,1),(2.2,1.0,.95),(0,1.9,.5)): path=np.maximum(path,a*np.exp(-((Y-yy0-(n-.5)*1.6)/w)**2))
    path*=np.clip((X+1)/7,.25,1)
    r=np.hypot(X-0,Y-0); path=np.maximum(path,.85*np.exp(-((r-2.6)/1.1)**2))
    for sx,sy in ((10,6),(15.5,6),(20.5,6),(25.5,6),(12.1,-6),(16.9,-6),(21.4,-6),(27.1,-6),(-20,0),(29,-.85),(29,.85),(6.7,-4.2)): path=np.maximum(path,.9*np.exp(-(((X-sx)/1.1)**2+((Y-sy)/1.7)**2)))
    path=np.clip(path*(.7+.6*norm(n2)),0,1)
    sc=np.zeros((H,W),np.float32); r2=np.random.default_rng(8); im=Image.new("L",(W,H),0); d=ImageDraw.Draw(im)
    for _ in range(5000):
        x,y=r2.random()*W,r2.random()*H
        if r2.random()>path[int(y),int(x)]+.1: continue
        a=r2.normal(0,.5); L=r2.uniform(2,16); d.line((x,y,x+L*math.cos(a),y+L*math.sin(a)),fill=int(r2.uniform(40,200)),width=1)
    save("floorwear.png",np.stack([path,norm(n*.6+n2*.4),np.asarray(im)/255.],-1))
def damage():
    """whole building in plan, 5 cm px. R leaks in the upper ceiling, G leaks in the lower soffit, B slow drift"""
    import field as F
    W,H=1800,620; X=np.linspace(F.X0,F.X1,W)[None,:]; Y=np.linspace(F.Y0,F.Y1,H)[:,None]; n=fbm(H,W,5,24,.6,41); n2=fbm(H,W,5,24,.6,42); wx=(n-.5)*2.2; wy=(n2-.5)*2.2
    u=F.fld(F.UP,X+wx,Y+wy,1.5); l=F.fld(F.LO,X+wx,Y+wy,1.5)
    save("damage.png",np.stack([u,l,norm(n)],-1))

def walls():
    """photo based paint detail. R plaster luminance detail, G fine craquelure from a photo, B roughness detail"""
    A=r"{{FOLDER}}/assets/"
    a=np.asarray(Image.open(A+"ph_painted_plaster_wall/Diffuse.jpg").convert("L")).astype(np.float32)/255; hp=norm(a-ni.gaussian_filter(a,160,mode="wrap"),.3,99.7)
    p=np.asarray(Image.open(A+"ph_peeling_painted_wall/Diffuse.jpg").convert("RGB")).astype(np.float32)/255; sat=(p.max(-1)-p.min(-1))/(p.max(-1)+1e-3); gone=np.clip((.24-sat)/.10,0,1)
    r=np.asarray(Image.open(A+"ph_painted_plaster_wall/Rough.jpg").convert("L")).astype(np.float32)/255
    save("walls.png",np.stack([hp,gone,norm(r)],-1))
if __name__=="__main__":
    for n in (sys.argv[1:] or ["terrazzo","tile_acoustic","stains","grime","peel","floorwear"]): globals()[n]()

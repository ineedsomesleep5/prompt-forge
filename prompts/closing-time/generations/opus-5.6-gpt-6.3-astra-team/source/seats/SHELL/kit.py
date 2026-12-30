"""MX: MB plus UVs and extra face attributes, and the building parts used everywhere"""
from geo import *; from geo import _a,_h,_v,_vh
import mats as MT, field as FL
M=MT.M; R=random.Random(1983)
class MX(MB):
    def __init__(s): super().__init__(); s.uv={}; s.at={}
    def add(s,v,f,mat,rnd=None,smooth=False,uv=None,st=None,**at):
        n=len(s.f); super().add(v,f,mat if not isinstance(mat,str) else (M.get(mat) or mat),rnd,smooth)
        if uv is not None: s.uv.setdefault("uv",{}).update({n+i:q for i,q in enumerate(uv)})
        if st is not None: s.uv.setdefault("st",{}).update({n+i:q for i,q in enumerate(st)})
        for k,x in at.items(): s.at.setdefault(k,{}).update({n+i:x for i in range(len(f))})
    def quad(s,p,mat,rnd=None,uv=True,**at): s.add(p,[tuple(range(len(p)))],mat,rnd,uv=[[(0,0),(1,0),(1,1),(0,1)][:len(p)]] if uv else None,**at)
    def wood(s,p0,p1,w,h,mat="oak",up=(0,0,1),ch=.004,rnd=None):
        n=len(s.v); nf=len(s.f); s.beam(p0,p1,w,h,mat,up,ch,rnd); a=Vector(p0); d=(Vector(p1)-a).normalized(); o=R.random()*5; U=s.uv.setdefault("uv",{}); upv=Vector(up); sd=upv.cross(d)
        for i in range(nf,len(s.f)): U[i]=[((Vector(s.v[k])-a).dot(d)+o,(Vector(s.v[k])-a).dot(sd)+(Vector(s.v[k])-a).dot(upv)) for k in s.f[i]]
    def mesh(s,name):
        me=super().mesh(name)
        for nm,d in s.uv.items():
            l=me.uv_layers.new(name=nm,do_init=False); arr=np.zeros((len(me.loops),2),np.float32); k=0
            for i,f in enumerate(s.f):
                q=d.get(i)
                if q is not None: arr[k:k+len(f)]=q
                k+=len(f)
            l.data.foreach_set("uv",arr.ravel())
        for nm,d in s.at.items():
            a=me.attributes.new(nm,"FLOAT","FACE"); arr=np.zeros(len(s.f),np.float32)
            for i,x in d.items(): arr[i]=x
            a.data.foreach_set("value",arr)
        return me
def inside(poly,x,y):
    c=False; n=len(poly); j=n-1
    for i in range(n):
        (a,b),(p,q)=poly[i],poly[j]
        if (b>y)!=(q>y) and x<(p-a)*(y-b)/(q-b)+a: c=not c
        j=i
    return c
def offset_poly(poly,d):
    """inset a CCW polygon by d (mitred)"""
    n=len(poly); o=[]
    for i in range(n):
        p,q,r=Vector(poly[i-1]),Vector(poly[i]),Vector(poly[(i+1)%n]); a=(q-p).normalized(); b=(r-q).normalized(); na,nb=Vector((-a.y,a.x)),Vector((-b.y,b.x)); m=na+nb; m=m/max(m.length_squared,1e-6)*2; o.append((q.x+m.x*d,q.y+m.y*d))
    return o
def seg_iter(path,closed,step,gap=0.0,phase=0.0):
    """split every leg of a path in about equal pieces: yields p,q,leg direction, left normal"""
    n=len(path)
    for i in range(n if closed else n-1):
        a,b=Vector(path[i]),Vector(path[(i+1)%n]); L=(b-a).length; k=max(1,round(L/step)); d=(b-a)/L; nn=Vector((-d.y,d.x))
        for j in range(k): yield a+d*(L*j/k+gap/2),a+d*(L*(j+1)/k-gap/2),d,nn,i

# ------------------------------------------------------------------ one floor surface, every inlay cut into the mesh
def terrazzo_mesh(name,outline,holes=(),grid=1.2,inlay=True,cracks=(),patches=(),band=.6,col=None,z=0.0,mat="floor",joints=(7.5,19.9,32.3),x0=.5):
    V2=[];E=[]
    def loop(p,closed=True):
        o=len(V2); V2.extend(Vector(q) for q in p); n=len(p); E.extend((o+i,o+(i+1)%n) for i in range(n if closed else n-1))
    loop(outline); [loop(h) for h in holes]; xs=[p[0] for p in outline]; ys=[p[1] for p in outline]; bw=.0028
    gx=[x0+grid*k for k in range(-40,80) if min(xs)-.1<x0+grid*k<max(xs)+.1]; gy=[grid*(k+.5) for k in range(-16,16) if min(ys)<grid*(k+.5)<max(ys)]
    for x in gx:
        for s in (-bw,bw): loop([(x+s,min(ys)-.1),(x+s,max(ys)+.1)],False)
    for y in gy:
        for s in (-bw,bw): loop([(min(xs)-.1,y+s),(max(xs)+.1,y+s)],False)
    for x in joints:
        for s in (-.012,-.007,.007,.012): loop([(x+s,min(ys)-.1),(x+s,max(ys)+.1)],False)
    ins=[offset_poly(outline,band+s) for s in (-bw,bw)]; [loop(p) for p in ins]; circ=lambda r,n=128:[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)) for i in range(n)]
    dia=[9.5+4*k for k in range(5)] if inlay else []; RT=[(1.0,.42)]
    for c in dia:
        for h in (1.0,.42):
            for s in (-bw*1.4,bw*1.4): loop([(c+h+s,0),(c,h+s),(c-h-s,0),(c,-h-s)])
    rings=(1.95,2.6,2.78,2.90) if inlay else ()
    for r in rings:
        for s in (-bw,bw): loop(circ(r+s))
    star=[]
    if inlay:
        for i in range(32): a=2*math.pi*i/32; star.append((( 1.95 if i%4==0 else 1.45 if i%4==2 else .92)-.012,a))
        st=[(r*math.cos(a),r*math.sin(a)) for r,a in star]; loop(st)
        for i in range(0,32,2): loop([(0.30*math.cos(star[i][1]),.30*math.sin(star[i][1])),st[i]],False)
        loop(circ(.62,64))
        for i in range(24):                                       # teal/cream teeth in the ring band
            a=2*math.pi*i/24; w=math.pi/24; loop([(1.99*math.cos(a-w),1.99*math.sin(a-w)),(2.56*math.cos(a),2.56*math.sin(a)),(1.99*math.cos(a+w),1.99*math.sin(a+w))])
    for pts,w in cracks:
        n=len(pts); L=[];Rr=[]
        for i,p in enumerate(pts):
            d=(Vector(pts[min(i+1,n-1)])-Vector(pts[max(i-1,0)])).normalized(); k=w*(1-abs(2*i/(n-1)-1)**3)*.5+.0003; L.append((p[0]-d.y*k,p[1]+d.x*k)); Rr.append((p[0]+d.y*k,p[1]-d.x*k))
        loop(L+Rr[::-1])
    for (a,b,c,d) in patches: loop([(a,c),(b,c),(b,d),(a,d)])
    vo,_,fo,_,_,_=delaunay_2d_cdt(V2,E,[],1,1e-6,False) if False else delaunay_2d_cdt(V2,E,[],0,1e-6,False)
    P=np.array([(v.x,v.y) for v in vo]); ctr=np.array([P[list(f)].mean(0) for f in fo]); n=len(fo); cls=np.zeros(n); rnd=np.zeros(n); keep=np.ones(n,bool); x,y=ctr[:,0],ctr[:,1]
    def pip(poly):
        c=np.zeros(n,bool); q=np.array(poly); j=len(q)-1
        for i in range(len(q)):
            (a,b),(p_,q_)=q[i],q[j]
            if q_!=b: c^=((b>y)!=(q_>y))&(x<(p_-a)*(y-b)/(q_-b)+a)
            j=i
        return c
    keep&=pip(outline)
    for h in holes: keep&=~pip(h)
    ix=np.floor((x-x0)/grid); iy=np.floor((y-grid/2)/grid); H=lambda a,b,s=0: np.modf(np.abs(np.sin(a*12.9898+b*78.233+s*37.7)*43758.5453))[0]
    rnd[:]=H(ix,iy); dx=np.abs(x-x0-grid*np.round((x-x0)/grid)); dy=np.abs(y-grid/2-grid*np.round((y-grid/2)/grid))
    cls[(H(ix,iy,3)>.985)]=7
    b_in=~pip(offset_poly(outline,band)); cls[b_in]=1
    strip=(dx<bw)|(dy<bw); ln=np.where(dx<bw,H(np.round((x-x0)/grid),iy,5),H(ix,np.round((y-grid/2)/grid),6)); cls[strip]=np.where(ln[strip]>.94,5,4)
    e1,e2=pip(offset_poly(outline,band-bw)),pip(offset_poly(outline,band+bw)); cls[e1&~e2]=4
    for c in dia:
        m=np.abs(x-c)+np.abs(y); o=m<1.0+bw*1.4; cls[o]=2; rnd[o]=H(c,1.0); t=np.abs(m-1.0)<bw*1.4; cls[t]=4; o=m<.42; cls[o]=3; rnd[o]=H(c,2.0); cls[np.abs(m-.42)<bw*1.4]=4
    if inlay:
        r=np.hypot(x,y); ang=np.arctan2(y,x)%(2*math.pi)
        cls[r<1.95]=0; rnd[r<1.95]=.31; s_in=pip(st); half=(np.floor(ang/(2*math.pi/32))%2)>0; cls[s_in]=np.where(half[s_in],2,3); rnd[s_in]=.52; cls[r<.62]=0; rnd[r<.62]=.77
        a=(r>1.95)&(r<2.6); cls[a]=2; rnd[a]=np.floor(ang[a]/(2*math.pi/8))*.113+.05; k=np.zeros(n,bool)
        for i in range(24): t=2*math.pi*i/24; w=math.pi/24; k|=pip([(1.99*math.cos(t-w),1.99*math.sin(t-w)),(2.56*math.cos(t),2.56*math.sin(t)),(1.99*math.cos(t+w),1.99*math.sin(t+w))])
        cls[k]=0; a=(r>2.6)&(r<2.78); cls[a]=0; a=(r>2.78)&(r<2.90); cls[a]=3
        for q in rings: cls[np.abs(r-q)<bw]=4
    for x_ in joints: d=np.abs(x-x_); cls[d<.012]=4; cls[d<.007]=5
    for (a,b,c,d) in patches: k=(x>a)&(x<b)&(y>c)&(y<d); cls[k]=6
    for pts,w in cracks:
        q=np.array(pts); near=(x>q[:,0].min()-.01)&(x<q[:,0].max()+.01)&(y>q[:,1].min()-.01)&(y<q[:,1].max()+.01); idx=np.where(near&keep)[0]; m=len(pts)
        for i in range(m-1):
            a,b=q[i],q[i+1]; d=b-a; L2=(d**2).sum(); t=np.clip(((x[idx]-a[0])*d[0]+(y[idx]-a[1])*d[1])/L2,0,1); dd=np.hypot(x[idx]-a[0]-t*d[0],y[idx]-a[1]-t*d[1]); k=w*(1-abs(2*(i+t)/(m-1)-1)**3)*.5+.0003; cls[idx[dd<k*.98]]=5
    B=MX(); fs=[tuple(f) for f,k in zip(fo,keep) if k]; B.add([(v.x,v.y,z) for v in vo],fs,mat); K=np.where(keep)[0]
    a_=P[[f[0] for f in fs]];b_=P[[f[1] for f in fs]];c_=P[[f[2] for f in fs]]; neg=((b_-a_)[:,0]*(c_-a_)[:,1]-(b_-a_)[:,1]*(c_-a_)[:,0])<0
    B.f=[f[::-1] if q else f for f,q in zip(B.f,neg)]; B.r=[float(rnd[k]) for k in K]; B.at["cls"]={i:float(cls[k]) for i,k in enumerate(K)}
    ob=B.obj(name,col); print(name,"tris",len(fs),flush=True); return ob
def crack(x,y,a,n,step=.09,j=.35,w=.0022):
    p=[(x,y)]
    for i in range(n): a+=R.gauss(0,j); x+=math.cos(a)*step*R.uniform(.6,1.4); y+=math.sin(a)*step*R.uniform(.6,1.4); p.append((x,y)); a-=(a-0)*0
    return p,w

# ------------------------------------------------------------------ suspended ceiling
def ceiling(B,T,x0,x1,y0,y1,z,ok,dmg,pl_top,pitch=.6,miss=.045,wires=True,skip=()):
    """tiles into B, T-bars + wires into T. ok(x,y): tile wanted. returns the holes [(x,y)]"""
    nx,ny=int(round((x1-x0)/pitch)),int(round((y1-y0)/pitch)); holes=[]
    zz=np.array([[z+R.gauss(0,.0022)-.018*float(dmg(x0+i*pitch,y0+j*pitch))**2*R.random() for j in range(ny+1)] for i in range(nx+1)]); has=np.zeros((nx+2,ny+2),bool)
    for i in range(nx):
        for j in range(ny):
            cx,cy=x0+(i+.5)*pitch,y0+(j+.5)*pitch
            if ok(cx,cy) and not any(a<cx<b and c<cy<d for a,b,c,d in skip): has[i+1,j+1]=True
    for i in range(nx):
        for j in range(ny):
            if not has[i+1,j+1]: continue
            cx,cy=x0+(i+.5)*pitch,y0+(j+.5)*pitch; d=float(dmg(cx,cy))+R.gauss(0,.07); d=min(max(d,0),1.1); q=[zz[i,j],zz[i+1,j],zz[i+1,j+1],zz[i,j+1]]; h=pitch/2-.004
            if R.random()<miss+max(0,d-.38)*1.15:
                holes.append((cx,cy,d))
                if R.random()<.16: hang(B,cx,cy,z,h)
                continue
            sag=(d**1.7)*R.uniform(.012,.065)+R.uniform(0,.003); stain=0.0
            if d>.16 or R.random()<.07: stain=min(1.25,.35+d*1.1+R.uniform(-.1,.2)) if d>.16 else R.uniform(.2,.6)
            rot=R.randrange(4); cell=R.randrange(16); r=R.random(); n=1 if sag<.006 else 4; v=[];f=[];uv=[];st=[]; tilt=R.random()<.018
            for a in range(n+1):
                for b in range(n+1):
                    u,w=a/n,b/n; zc=(q[0]*(1-u)+q[1]*u)*(1-w)+(q[3]*(1-u)+q[2]*u)*w; bul=(1-(2*u-1)**2)*(1-(2*w-1)**2); v.append((cx+(2*u-1)*h,cy+(2*w-1)*h,zc-sag*bul+(.05*u if tilt else 0)))
            def uvr(u,w):
                for _ in range(rot): u,w=1-w,u
                return u,w
            def sta(u,w): u,w=uvr(u,w); return ((cell%4+.03+u*.94)/4,1-((cell//4+.97-w*.94)/4))
            for a in range(n):
                for b in range(n):
                    k=lambda p,q_: p*(n+1)+q_; c=[(a,b),(a,b+1),(a+1,b+1),(a+1,b)]; f.append(tuple(k(*e) for e in c)); uv.append([uvr(e[0]/n,e[1]/n) for e in c]); st.append([sta(e[0]/n,e[1]/n) for e in c])
            B.add(v,f,"ctile",r,n>1,uv=uv,st=st,stain=stain)
            if d>.25 or tilt:
                for (a,b) in (((0,0),(1,0)),((1,0),(1,1)),((1,1),(0,1)),((0,1),(0,0))): p=[(cx+(2*a[0]-1)*h,cy+(2*a[1]-1)*h,z),(cx+(2*b[0]-1)*h,cy+(2*b[1]-1)*h,z)]; B.quad([p[0],p[1],(*p[1][:2],z+.016),(*p[0][:2],z+.016)],"ctile",r,stain=stain)
    n0=0
    for i in range(nx+1):
        for j in range(ny+1):
            for (a,b,need) in ((i+1,j,has[i+1,j] or has[i+1,j+1]),(i,j+1,has[i,j+1] or has[i+1,j+1])):
                if a>nx or b>ny or not need: continue
                p,q=(x0+i*pitch,y0+j*pitch,zz[i,j]),(x0+a*pitch,y0+b*pitch,zz[a,b]); d=float(dmg(*p[:2]))
                if d>.72 and R.random()<.22:
                    if R.random()<.6: q=(q[0]+R.uniform(-.1,.1),q[1]+R.uniform(-.1,.1),q[2]-R.uniform(.05,.35))
                    else: continue
                r=R.random(); dirx=a>i; e=.012
                if dirx: T.quad([(p[0],p[1]-e,p[2]-.001),(p[0],p[1]+e,p[2]-.001),(q[0],q[1]+e,q[2]-.001),(q[0],q[1]-e,q[2]-.001)],"tbar",r,uv=False); T.box((0,0),(0,0),(0,0),"tbar") if False else None
                else: T.quad([(p[0]+e,p[1],p[2]-.0012),(p[0]-e,p[1],p[2]-.0012),(q[0]-e,q[1],q[2]-.0012),(q[0]+e,q[1],q[2]-.0012)],"tbar",r,uv=False)
                P,Q=Vector(p),Vector(q); T.beam(P+Vector((0,0,.016)),Q+Vector((0,0,.016)),.0016,.034,"tbar",rnd=r); n0+=1
            if wires and i%2==0 and j%2==0 and (has[i+1,j+1] or has[i,j]): x,y=x0+i*pitch,y0+j*pitch; T.beam((x,y,zz[i,j]+.03),(x+R.uniform(-.03,.03),y+R.uniform(-.03,.03),pl_top),.0026,.0026,"wire")
    return holes
def hang(B,cx,cy,z,h):
    """a broken half still held by one bar"""
    ax=R.randrange(4); [R.random() for _ in range(9)]; r=R.random(); Q=random.Random(int(cx*977+cy*3571)); L=Q.uniform(.20,.42); ang=Q.uniform(1.0,1.75); n=15; top=[];bot=[]
    for i in range(n):
        w=(i/(n-1)*2-1)*h; j=.75*j+Q.gauss(0,.16) if i else Q.uniform(-.35,.1); l=L*max(.18,1+j+Q.gauss(0,.05)); p=[(-h,w,0),(-h+l*math.cos(ang),w,-l*math.sin(ang))]
        for lst,(a,b,c) in zip((top,bot),p):
            for _ in range(ax): a,b=-b,a
            lst.append((cx+a,cy+b,z+c))
    v=top+bot; f=[(i,i+1,n+i+1,n+i) for i in range(n-1)]; uv=[[(i/(n-1),0),((i+1)/(n-1),0),((i+1)/(n-1),.7),(i/(n-1),.7)] for i in range(n-1)]; B.add(v,f,"ctile",r,uv=uv,st=[[(a*.2+.03,b*.2+.03) for a,b in q] for q in uv],stain=1.35); e1=(Vector(top[-1])-Vector(top[0])).normalized(); e2=(Vector(bot[n//2])-Vector(top[n//2])).normalized(); nn=e1.cross(e2)*.015; nn=nn if nn.z>0 or abs(nn.z)<.004 else -nn
    w=[Vector(p)+nn for p in v]; B.add(w,[q[::-1] for q in f],"fibre",r); B.add([Vector(p) for p in bot]+w[n:],[(i,i+1,n+i+1,n+i) for i in range(n-1)],"fibre",r); [B.add([Vector(top[k]),Vector(bot[k]),w[n+k],w[k]],[(0,1,2,3)],"fibre",r) for k in (0,n-1)]
def cable(B,p,q,sag,r=.004,mat="cable",n=10,wob=.03):
    P,Q=Vector(p),Vector(q); pts=[]
    for i in range(n+1): t=i/n; pts.append(P.lerp(Q,t)+Vector((R.gauss(0,wob)*(0<i<n),R.gauss(0,wob)*(0<i<n),-sag*4*t*(1-t))))
    B.tube(pts,r,mat,6)

# ------------------------------------------------------------------ real wall tiles
def tiles(B,p0,p1,z0,z1,size=.15,mat="tile_w",accent=None,dmg=0.02,proud=.009,joint=.003,ch=.0013,side=-1,missing=None):
    """glazed tiles on the line p0-p1, facing to the right of travel (side=-1) or left (+1)"""
    a,b=Vector((*p0,0)),Vector((*p1,0)); L=(b-a).length; d=(b-a)/L; nn=Vector((-d.y,d.x,0))*side; k=max(1,round(L/size)); m=max(1,round((z1-z0)/size)); w,h=L/k,(z1-z0)/m
    B.add([a+Vector((0,0,z0))+nn*.002,b+Vector((0,0,z0))+nn*.002,b+Vector((0,0,z1))+nn*.002,a+Vector((0,0,z1))+nn*.002],[(0,1,2,3) if side<0 else (3,2,1,0)],"grout",.5)
    for i in range(k):
        for j in range(m):
            pm=dmg*(3.0 if j<2 else 1)
            if R.random()<pm*.35 or (missing and missing(i,j,k,m)): continue
            mt=(accent(i,j,k,m) if accent else None) or mat; c=a+d*(w*(i+.5))+Vector((0,0,z0+h*(j+.5)))+nn*(proud/2+R.gauss(0,.0004)); ta,tb=R.gauss(0,.0035),R.gauss(0,.0035); u=(d+nn*ta).normalized(); up=(Vector((0,0,1))+nn*tb).normalized(); f=u.cross(up)*1.0
            M4=Matrix(((u.x,f.x,up.x,c.x),(u.y,f.y,up.y,c.y),(u.z,f.z,up.z,c.z),(0,0,0,1))); B.box((-w/2+joint/2,w/2-joint/2),(-proud/2,proud/2),(-h/2+joint/2,h/2-joint/2),mt,ch,M4)

# ------------------------------------------------------------------ glazed shopfront
def shopfront(B,G,p0,p1,z0,z1,side,mat="bronze",door=None,ajar=0.0,pane=1.55,fr=.05,dep=.10,transom=2.12,missing=(),kick=.28,glass="shopglass"):
    """frame p0-p1 (left/right seen from the mall), depth goes inwards (side=+1 left of travel). door=(centre, leaves)"""
    a,b=Vector((*p0,0)),Vector((*p1,0)); L=(b-a).length; d=(b-a)/L; nn=Vector((-d.y,d.x,0))*side; Z=Vector((0,0,1)); at=lambda s,z,o=0.0: a+d*s+Z*z+nn*o; H=z1-z0
    def bar(s0,z_0,s1,z_1,w=fr,dp=dep,o=None): B.beam(at(s0,z0+z_0,dp/2 if o is None else o),at(s1,z0+z_1,dp/2 if o is None else o),w if abs(s1-s0)<1e-6 else dp,dp if abs(s1-s0)<1e-6 else w,mat,ch=.002) if abs(s1-s0)>1e-6 else B.beam(at(s0,z0+z_0,dp/2 if o is None else o),at(s1,z0+z_1,dp/2 if o is None else o),dp,w,mat,up=tuple(d),ch=.002)
    def pan(s0,z_0,s1,z_1,o=dep*.45,k=None):
        k=k if k is not None else R.random(); t1,t2=R.gauss(0,.0028),R.gauss(0,.0028); v=[at(s0,z0+z_0,o-t1-t2),at(s1,z0+z_0,o+t1-t2),at(s1,z0+z_1,o+t1+t2),at(s0,z0+z_1,o-t1+t2)]; G.add(v if side>0 else v,[(0,1,2,3)],glass,k)
    doors=[]
    if door: c,n=door; w=.92; doors=[(c-w*n/2+i*w,c-w*n/2+(i+1)*w) for i in range(n)]
    st=[0.0]; ed=[(0.0,doors[0][0]),(doors[-1][1],L)] if doors else [(0.0,L)]; bar(fr/2,0,fr/2,H); bar(L-fr/2,0,L-fr/2,H); bar(0,H-fr/2,L,H-fr/2); hasT=H>transom+.35
    if hasT: bar(0,transom,L,transom)
    for (s0,s1) in ed:
        if s1-s0<.12: continue
        k=max(1,round((s1-s0)/pane)); w=(s1-s0)/k; B.beam(at(s0,z0+kick/2,dep*.5),at(s1,z0+kick/2,dep*.5),dep*.8,kick,mat,ch=.003)
        for i in range(k):
            if i: bar(s0+w*i,0,s0+w*i,H)
            if (round(s0,2),i) in missing: continue
            pan(s0+w*i,kick,s0+w*(i+1),transom if hasT else H)
            if hasT: pan(s0+w*i,transom,s0+w*(i+1),H)
    for i,(s0,s1) in enumerate(doors):
        bar(s0,0,s0,H); bar(s1,0,s1,H); hinge=s0 if i%2==0 else s1; sg=1 if i%2==0 else -1; w=s1-s0-.02; ang=ajar if i==0 else 0.0; dd=(d*sg*math.cos(ang)+nn*math.sin(ang)); o0=at(hinge+sg*.01,z0,dep*.5); n2=Z.cross(dd)
        def q(s,z,o=0.0): return o0+dd*s+Z*z+n2*o
        ht=(transom if hasT else H)-.03
        for (s,z,s_,z_,ww) in ((.025,.01,.025,ht,.06),(w-.03,.01,w-.03,ht,.06)): B.beam(q(s,z),q(s_,z_),.045,ww,mat,up=tuple(dd),ch=.002)
        for z,ww in ((.13,.24),(ht-.04,.08),(1.02,.045)): B.beam(q(.03,z),q(w-.03,z),.045,ww,mat,ch=.002)
        B.tube([q(.10,1.02,.045),q(.10,1.02,.075),q(w-.1,1.02,.075),q(w-.1,1.02,.045)],.011,"alu",8); G.add([q(.05,.24),q(w-.06,.24),q(w-.06,ht-.07),q(.05,ht-.07)],[(0,1,2,3)],glass,R.random())
        if hasT: pan(s0,transom,s1,H)
def grille(B,p0,p1,z0,z1,off,side,mat="alu",pitch=.075,link=.22,curve=True):
    """roller grille: rods with links, hanging in front (off metres along the inward normal)"""
    a,b=Vector((*p0,0)),Vector((*p1,0)); L=(b-a).length; d=(b-a)/L; nn=Vector((-d.y,d.x,0))*side*off; n=int((z1-z0)/pitch); Z=Vector((0,0,1)); k=int(L/link)
    for i in range(n): z=z0+.08+i*pitch; s=R.gauss(0,.0015); B.beam(a+nn+Z*(z+s),b+nn+Z*(z+R.gauss(0,.0015)),.007,.007,mat)
    for j in range(k+1):
        s=L*j/k
        for i in range(n-1):
            if (i+j)%2==0: z=z0+.08+i*pitch; p=a+d*s+nn; B.beam(p+Z*(z-.008),p+Z*(z+pitch+.008),.0035,.016,mat,up=tuple(d))
    B.beam(a+nn+Z*(z0+.03),b+nn+Z*(z0+.03),.03,.07,mat,ch=.003)

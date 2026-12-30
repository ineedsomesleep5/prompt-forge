"""railings, shopfront frames, skylight, lamps, food court shell, west wing"""
from kit import *; from kit import _a,_h,_v,_vh
import zone_a as A
Z0,Z1,SF,CE=ct.Z0,ct.Z1,ct.SOFFIT,ct.CEIL; X41=ct.CONC_X[1]; m=M
def railings(Z):
    B,G=MX(),MX(); out=-.09; H=1.02
    def post(p,z=Z1):
        x,y=p; B.tube([(x,y,z),(x,y,z+H-.03)],.0205,"brass",12); B.lathe([(.055,0),(.055,.006),(.045,.012),(.026,.020),(.0205,.034)],(x,y,z),m["brass"],16); B.lathe([(.0205,H-.10),(.027,H-.09),(.030,H-.05),(.036,H-.035)],(x,y,z),m["brass"],12)
    prev=None
    for p,q,d,n,i in seg_iter(VOID,True,1.22):
        if abs(p.x-ct.LANDING_X[0])<.01 and abs(q.x-ct.LANDING_X[0])<.01 and min(abs(p.y),abs(q.y))<1.62: continue
        P,Q=p+n*out,q+n*out; post(P)
        if abs(q.x-ct.LANDING_X[0])<.01 and abs(abs(q.y)-1.7)<.5: post(Q)
        mid=(P+Q)/2; key=(round(mid.x,1),round(mid.y,1)); near=lambda x,y: math.hypot(mid.x-x,mid.y-y)<.62; L=(Q-P).length
        kind="none" if near(23.9,-3.7) or near(3.0,-4.6) else "crazed" if near(13.0,3.7) else "stub" if near(28.8,3.7) else "ok"
        t=R.gauss(0,.004); c=lambda s,z,o=0.0:(P.x+d.x*s-n.x*o,P.y+d.y*s-n.y*o,Z1+z)
        if kind in("ok","crazed"):
            a,b=.045,L-.045; G.add([c(a,.09,t),c(b,.09,-t*.3),c(b,.90,-t),c(a,.90,t*.3)],[(0,1,2,3)],"smoked" if kind=="ok" else "crazed"); B.beam(c(a,.903),c(b,.903),.009,.004,"glassedge"); B.beam(c(a,.088),c(b,.088),.009,.004,"glassedge")
        elif kind=="stub":
            v=[c(.045,.09)]; f=[]; N=14
            for k in range(N+1): v.append(c(.045+(L-.09)*k/N,.09+max(0,R.gauss(.10,.07))*(1.6 if k<3 or k>N-3 else .6)))
            v.append(c(L-.045,.09)); G.add(v,[(0,k,k+1) for k in range(1,N+2)],"smoked")
        if kind!="none":
            for s in (.045,L-.045):
                for z in (.22,.77): B.box((-.02,.02),(-.012,.012),(-.022,.022),"brass",.004,Matrix.Translation(c(s,z))@Matrix.Rotation(math.atan2(d.y,d.x),4,'Z'))
        else:                                                    # taped off
            for z in (.35,.72):
                pts=[c(.0+L*k/12,z-.10*math.sin(math.pi*k/12)+.012*math.sin(k*2.1)) for k in range(13)]; v=[];[v.extend((a_,(a_[0],a_[1],a_[2]-.05+.01*math.sin(k_*1.3)))) for k_,a_ in enumerate(pts)]; B.add(v,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(12)],"tape",smooth=True)
            for z in (.36,.74): B.lathe([(.022,-.03),(.023,.03)],c(0,z),m["tape"],10)
        rr=R.random() if (hash(key)%2) else .5; B.wood((P.x-d.x*.0,P.y-d.y*.0,Z1+H),(Q.x,Q.y,Z1+H),.088,.056,ch=.019)
    B.obj("SHELL_railing",Z["UPPER"]); G.obj("SHELL_railing_glass",Z["UPPER"])

def paper(B,p0,p1,z0,z1,off,side,gap=.03):
    """brown paper taped to the inside of the glass, sheet by sheet, some slipped"""
    a,b=Vector((*p0,0)),Vector((*p1,0)); L=(b-a).length; d=(b-a)/L; nn=Vector((-d.y,d.x,0))*side; s=0
    while s<L-.2:
        w=min(R.uniform(.75,.95),L-s); top=z1-R.uniform(0,.12); drop=R.random()<.18; n=6; v=[];f=[]
        for i in range(n+1):
            for j in range(n+1): u,t=i/n,j/n; v.append(a+d*(s+w*u)+Vector((0,0,z0+(top-z0)*t-(.5*u*t if drop else 0)))+nn*(off+.02+.012*math.sin(u*5+s)+R.gauss(0,.006)+(.10*(t**3)*u if drop else 0)))
        for i in range(n):
            for j in range(n): f.append((i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1))
        B.add(v,f,"kraft",smooth=True); s+=w+R.uniform(-.03,gap)

def sign(B,p0,p1,z0,z1,off,side,cell,back="alu"):
    """little plate from the 4x2 atlas"""
    a,b=Vector((*p0,0)),Vector((*p1,0)); d=(b-a).normalized(); nn=Vector((-d.y,d.x,0))*side*off; i,j=cell%4,cell//4; U=[(i/4,1-(j+1)/2),((i+1)/4,1-(j+1)/2),((i+1)/4,1-j/2),(i/4,1-j/2)]
    if side<0: U=[U[1],U[0],U[3],U[2]]
    v=[a+nn+Vector((0,0,z0)),b+nn+Vector((0,0,z0)),b+nn+Vector((0,0,z1)),a+nn+Vector((0,0,z1))]; B.add(v,[(0,1,2,3)],"signs",uv=[U]); B.beam((a+b)/2+nn*.5+Vector((0,0,z0)),(a+b)/2+nn*.5+Vector((0,0,z1)),(b-a).length,off*.9,back,up=tuple(nn.normalized()))

STY={"TOYS":"teal","OPTIC":"alu","BOOKS":"oakframe","TAILOR":"bronze","DRUG":"alu","LUGGAGE":"bronze","PHOTO":"whitemetal","KITCHEN":"bronze"}
def shopfronts(Z):
    B,G=MX(),MX()
    for k,(nm,s,x0,x1) in ct.UPPER_STORES.items():
        y=s*(UY+.03); c=(x1-x0)*(.5 if k!="PHOTO" else .3); shopfront(B,G,(x0,y),(x1,y),Z1,UP_OPEN[1],s,STY[k],door=(c,2),ajar=.55 if k=="BOOKS" else 0.0,kick=.28 if k!="TOYS" else .5)
        B.box((x0,x1),(s*UY,s*(UY+.2)),(Z1-.01,Z1+.008),"brass",.002)
        if k in("LUGGAGE","DRUG"): grille(B,(x0+.03,s*UY),(x1-.03,s*UY),Z1+(.0 if k=="DRUG" else 1.25),UP_OPEN[1],-.02 if False else .012,s)
        if k=="TAILOR": paper(B,(x0+.06,y),(x1-.06,y),Z1+.3,Z1+2.05,.10,s)
        for x in (x0,x1): B.box((x-.03,x+.03),(s*(UY-.012),s*(UY+.02)),(Z1,UP_OPEN[1]),STY[k],.004)
        B.box((x0-.03,x1+.03),(s*(UY-.012),s*(UY+.02)),(UP_OPEN[1]-.02,UP_OPEN[1]+.04),STY[k],.004)
    sty={"RECORD":"bronze","JEWEL":"brass","FASHION":"alu","SHOES":"alu","PRETZEL":"alu","TV":"alu","TRAVEL":"bronze","ARCADE":"teal_lo"}
    for k,(nm,s,x0,x1) in ct.STORES.items():
        mt=sty[k]
        for x,g in ((x0,1),(x1,-1)):
            B.box((x,x+g*.022),(s*(SY-.012),s*(SY+.2)),(.006,OPEN_H),mt,.003)
            for yy in (.05,.095): B.box((x+g*.022,x+g*.055),(s*(SY+yy),s*(SY+yy+.006)),(.006,OPEN_H-.16),"alu",.001)
        B.box((x0+.02,x1-.02),(s*(SY-.012),s*(SY+.03)),(OPEN_H-.17,OPEN_H),mt,.004); B.box((x0+.02,x1-.02),(s*(SY+.13),s*(SY+.2)),(OPEN_H-.17,OPEN_H),mt,.004); B.box((x0+.02,x1-.02),(s*(SY+.03),s*(SY+.13)),(OPEN_H-.03,OPEN_H),"dark")
        if k!="FASHION": z=OPEN_H-.145; B.box((x0+.03,x1-.03),(s*(SY+.055),s*(SY+.092)),(z-.045,z+.03),"alu",.004); B.box(((x0+x1)/2-.06,(x0+x1)/2+.06),(s*(SY+.045),s*(SY+.10)),(z-.06,z-.03),"black",.004)
    # closed fronts: court ground, court upper, behind the escalators
    a,b=CX-_h+.7,CX+_h-.7
    shopfront(B,G,(a,_a+.03),(b,_a+.03),0,2.9,1,"bronze",door=((b-a)/2,2)); paper(B,(a+.05,_a+.03),(b-.05,_a+.03),.35,2.08,.10,1); sign(B,(a+1.1,_a+.12),(a+1.75,_a+.12),1.1,1.75,-.012,1,6)
    grille(B,(a+.03,-_a),(b-.03,-_a),0,2.9,.05,-1); shopfront(B,G,(a,-_a-.12),(b,-_a-.12),0,2.9,-1,"alu",door=((b-a)*.35,2))
    for s in (-1,1):
        shopfront(B,G,(a,s*(_a+.03)),(b,s*(_a+.03)),Z1,UP_OPEN[1],s,"bronze" if s>0 else "teal",door=((b-a)*.6,2)); B.quad([(a-.3,s*(_a+2.2),0),(b+.3,s*(_a+2.2),0),(b+.3,s*(_a+2.2),9),(a-.3,s*(_a+2.2),9)],"dark"); B.box((a-.3,b+.3),(s*(_a+.2),s*(_a+2.2)),(Z1-.4,Z1-.002),"conc"); B.box((a-.3,b+.3),(s*(_a+.2),s*(_a+2.2)),(-.05,-.004),"conc"); B.box((a-.3,b+.3),(s*(_a+.2),s*(_a+2.2)),(CE-1.4,CE-1.3),"dark")
        for x in (a-.28,b+.28): B.quad([(x,s*(_a+.2),0),(x,s*(_a+2.2),0),(x,s*(_a+2.2),9),(x,s*(_a+.2),9)],"dark")
        p,q=Vector((CX-_a,s*WEST_Y)),Vector((CX-_h,s*_a)); d=(q-p).normalized(); nn=Vector((-d.y,d.x))*s; p0,p1=p+d*1.4+nn*.03,p+d*5.6+nn*.03; shopfront(B,G,tuple(p0),tuple(p1),Z1,UP_OPEN[1],s,"alu",door=(2.1,2)); e0,e1=p0+nn*2-d*.4,p1+nn*2+d*.4; B.quad([(*e0,Z1),(*e1,Z1),(*e1,9),(*e0,9)],"dark"); paper(B,tuple(p0+d*.05),tuple(p1-d*.05),Z1+.3,Z1+2.05,.10,s) if s>0 else None
        for o in (-.4,):
            for e,f_ in ((p0+d*o,e0),(p1-d*o,e1)): B.quad([(*e,Z1),(*f_,Z1),(*f_,9),(*e,9)],"dark")
        x0,x1=35.0,38.2; y=s*(UY+.03); shopfront(B,G,(x0,y),(x1,y),Z1,UP_OPEN[1],s,"alu" if s>0 else "bronze",door=((x1-x0)*.5,2)); B.quad([(x0-.3,s*(UY+1.7),Z1),(x1+.3,s*(UY+1.7),Z1),(x1+.3,s*(UY+1.7),CE),(x0-.3,s*(UY+1.7),CE)],"dark"); B.box((x0-.3,x1+.3),(s*(UY+.2),s*(UY+1.7)),(Z1-.05,Z1-.002),"conc")
        paper(B,(x0+.05,y),(x1-.05,y),Z1+.3,Z1+2.1,.10,s) if s<0 else grille(B,(x0+.03,s*UY),(x1-.03,s*UY),Z1,UP_OPEN[1],.0,s)
        for x in (x0-.28,x1+.28): B.quad([(x,s*(UY+.2),Z1),(x,s*(UY+1.7),Z1),(x,s*(UY+1.7),CE),(x,s*(UY+.2),CE)],"dark")
    x0,x1=31.2,36.4; y=-(SY+.03); shopfront(B,G,(x0,y),(x1,y),0,2.75,-1,"bronze",door=(3.6,2)); paper(B,(x0+.05,y),(x1-.05,y),.3,2.1,.10,-1); sign(B,(x0+.5,y-.05),(x0+1.3,y-.05),1.0,1.8,-.012,-1,6); B.quad([(x0-.3,-7.4,0),(x1+.3,-7.4,0),(x1+.3,-7.4,3),(x0-.3,-7.4,3)],"dark"); B.box((x0-.3,x1+.3),(-7.4,-6.2),(-.05,-.004),"conc")
    # corrugated roller shutter behind the photo booth
    y=SY+.08; n=int(2.75/.075); v=[];f=[]
    for i in range(n*4+1): zz=2.75*i/(n*4); o=.012*math.sin(i*math.pi/2); v+=[(x0,y+o,zz),(x1,y+o,zz)]
    B.add(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n*4)],"teal_lo",smooth=True); B.box((x0,x1),(y-.03,y+.03),(.0,.09),"alu",.004); [B.box((x-.04,x+.04),(SY-.01,SY+.12),(0,2.75),"alu",.003) for x in (x0,x1)]; B.box((x0-.05,x1+.05),(SY-.30,SY-.056),(2.72,2.945),"teal_lo",.01)
    B.obj("SHELL_shopfronts",Z["UPPER"]); G.obj("SHELL_shopglass",Z["UPPER"])

def clip(poly,tri):
    """convex clip in 2D"""
    out=poly; n=len(tri)
    for i in range(n):
        (ax,ay),(bx,by)=tri[i],tri[(i+1)%n]; inp=out; out=[]; sd=lambda p:(bx-ax)*(p[1]-ay)-(by-ay)*(p[0]-ax)
        for j in range(len(inp)):
            p,q=inp[j-1],inp[j]; a,b=sd(p),sd(q)
            if (a>=0)!=(b>=0): t=a/(a-b); out.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
            if b>=0: out.append(q)
        if not out: return []
    return out
def pane(G,poly,to3,state,mat="skyglass",inset=.022):
    """poly 2D. states: ok, crack, broken (jagged rest at the edges), gone"""
    n=len(poly); cx,cy=sum(p[0] for p in poly)/n,sum(p[1] for p in poly)/n; q=[]
    for p in poly: d=math.hypot(p[0]-cx,p[1]-cy); k=max(0,(d-inset*1.4)/d) if d>1e-6 else 0; q.append((cx+(p[0]-cx)*k,cy+(p[1]-cy)*k))
    r=R.random()
    if state=="gone": return
    if state=="ok": G.add([to3(*p) for p in q],[tuple(range(n))],mat,r); return
    if state=="half":                                                # one straight-ish crack, a big piece left
        e=R.randrange(n); a,b=q[e],q[(e+1)%n]; k=R.uniform(.35,.65); N=7; pts=[]
        for i in range(N+1): t=i/N; w=R.uniform(.25,.6)*k*2; pts.append((a[0]+(b[0]-a[0])*t+(cx-a[0]-(b[0]-a[0])*t)*w,a[1]+(b[1]-a[1])*t+(cy-a[1]-(b[1]-a[1])*t)*w))
        G.add([to3(*p) for p in [a]+pts+[b]],[(0,i+1,i+2) for i in range(N)]+[(0,N+1,N+2)],mat,r)
    for e in range(n):
        if R.random()<(.25 if state=="broken" else .55): continue
        a,b=q[e],q[(e+1)%n]; L=math.dist(a,b); N=max(3,int(L/.09)); t0,t1=sorted((R.uniform(0,.45),R.uniform(.45,1))) ; v=[];
        for i in range(N+1): t=t0+(t1-t0)*i/N; w=(R.uniform(.02,.32) if i%2 else R.uniform(0,.08))*(math.sin(math.pi*i/N)+.15); bx,by=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t; v+=[(bx,by),(bx+(cx-bx)*w,by+(cy-by)*w)]
        G.add([to3(*p) for p in v],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(N)],mat,r)
HOLES=[(-5.35,3.20,10.10,.85),(-2.3,3.9,10.7,.62),(-3.0,-1.4,11.8,.62),(1.5,-2.5,11.2,.95),(-3.5,1.5,11.6,.75)]
HOLES2=[(-5.35,3.20,10.10,1.35),(-2.3,3.9,10.7,1.10),(-3.0,-1.4,11.8,.62),(1.5,-2.5,11.2,.95),(-3.5,1.5,11.6,1.10)]      # from f0700: the three holes whose shafts the hero wide sees are wider
def showkeys(ob,on_from=None,off_from=None):
    """constant keys on hide_render. on_from: visible from that frame. off_from: visible until the frame before"""
    k=on_from or off_from
    for f,h in ((1,bool(on_from)),(k-1,bool(on_from)),(k,not on_from)): ob.hide_render=h; ob.keyframe_insert("hide_render",frame=f)
    ob.hide_render=bool(on_from)
FHOLES=[(47.2,-1.3,.9),(47.0,4.2,1.1),(55,-5,1.3),(60,6,1.4),(52.8,8.6,.8),(62.5,-8.2,1.0)]
def skylight(Z):
    B,G=MX(),MX(); G0,G1=MX(),MX(); ap=Vector((CX,0,ct.SKY_APEX_Z)); zb=ct.SKY_BASE_Z
    B.ribbon(offset_poly(SKY,-.05),CE-.06,zb+.05,m["cream"],flip=True); B.ribbon(offset_poly(SKY,-.25),CE,zb+.3,m["tar"])
    for i in range(8):
        P,Q=Vector((*SKY[i],zb)),Vector((*SKY[(i+1)%8],zb)); d=(Q-P); L=d.length; d/=L; mid=(P+Q)/2; up=(ap-mid); S=up.length; up/=S; nn=d.cross(up); to=lambda s,t,o=0.0: mid+d*s+up*t+nn*o; tri=[(-L/2,0),(L/2,0),(0,S)]
        B.beam(P,ap,.065,.13,"teal",up=tuple(nn),ch=.004); B.beam(P-nn*.03,Q-nn*.03,.09,.13,"teal",ch=.004); tiers=[S*t for t in (0,.2,.4,.6,.8,1)]; cols=[-L/2+L*k/4 for k in range(5)]
        for t in tiers[1:-1]: w=L/2*(1-t/S); B.beam(to(-w,t,-.02),to(w,t,-.02),.045,.075,"teal",up=tuple(nn),ch=.003); B.beam(to(-w,t,.012),to(w,t,.012),.055,.006,"alu",up=tuple(nn))
        for s in cols[1:-1]: h=S*(1-abs(s)/(L/2)); B.beam(to(s,0,-.02),to(s,h,-.02),.045,.075,"teal",up=tuple(nn),ch=.003); B.beam(to(s,0,.012),to(s,h,.012),.055,.006,"alu",up=tuple(nn))
        for a,b in zip(tiers[:-1],tiers[1:]):
            for c,e in zip(cols[:-1],cols[1:]):
                poly=clip([(c,a),(e,a),(e,b),(c,b)],tri)
                if len(poly)<3 or abs(sum(poly[k-1][0]*poly[k][1]-poly[k][0]*poly[k-1][1] for k in range(len(poly))))<.02: continue
                w=to(sum(p[0] for p in poly)/len(poly),sum(p[1] for p in poly)/len(poly)); near=min(math.dist(w,h[:3])/h[3] for h in HOLES); u=R.random(); sta=lambda near: "gone" if near<.85 else "broken" if near<1.15 else "half" if u<.07 else "broken" if u<.12 else "ok"
                st=sta(near); st2=sta(min(math.dist(w,h[:3])/h[3] for h in HOLES2)); T3=lambda x,y,to=to: to(x,y,.004)
                pane(G if st==st2 else G0,poly,T3,st)
                if st!=st2: rs=R.getstate(); pane(G1,poly,T3,st2); R.setstate(rs)
    B.lathe([(.16,-.12),(.16,.05),(.05,.14),(0,.15)],tuple(ap),m["alu"],16)
    B.obj("SHELL_skylight",Z["COURT"]); G.obj("SHELL_skylight_glass",Z["COURT"]); showkeys(G0.obj("SHELL_skylight_glass_a",Z["COURT"]),off_from=700); showkeys(G1.obj("SHELL_skylight_glass_b",Z["COURT"]),on_from=700)

def tubeobj(name,x,y,z,L,axis,ev,Zc,dead=False,tilt=0.0,n=2,sep=.05):
    """n parallel tubes as one tagged object. origin at its centre"""
    T=MX(); mt="tube" if axis=="Y" else "tubex"
    for i in range(n):
        o=(i-(n-1)/2)*sep*2; a,b=((o,-L/2,0),(o,L/2,0)) if axis=="Y" else ((-L/2,o,0),(L/2,o,0)); T.tube([a,b],.0165,mt,10)
    ob=T.obj("SHELL_"+name,Zc); ob.location=(x,y,z); ob.rotation_euler=(tilt if axis=="Y" else 0,0 if axis=="Y" else tilt,0); ct.tag_lamp(ob,ev,"tube",1.0)
    if dead: ob["ct_fate"]="dead"
    return ob
def bar(B,x,y,z,W,axis,ev,Zc,top,dead=(),hangs=None,segs=3):
    """suspended strip light: steel body, white wings, segs tube pairs, rods"""
    L=2*W/segs
    for i in range(segs):
        c=-W+L*(i+.5); til=.13 if hangs==i else 0.0; dz=-.16 if hangs==i else 0;
        Rm=Matrix.Translation((x+(c if axis=="X" else 0),y+(c if axis=="Y" else 0),z+dz))@(Matrix.Rotation(math.pi/2,4,'Z') if axis=="Y" else Matrix.Identity(4))@Matrix.Rotation(-til,4,'Y'); h=L/2-.012
        B.box((-h,h),(-.045,.045),(.035,.10),"teal",.006,Rm); B.box((-h,h),(-.13,.13),(.030,.036),"reflector",0,Rm)
        for s in (-1,1): B.add([Rm@Vector(p) for p in ((-h,s*.13,.033),(h,s*.13,.033),(h,s*.155,-.012),(-h,s*.155,-.012))],[(0,1,2,3)],"reflector"); [B.box((e*h-.02,e*h+.02),(s*.05-.012,s*.05+.012),(-.022,.035),"tubedead",.003,Rm) for e in (-1,1)]
        for e in (-.8,.8):
            p=Rm@Vector((e*h,0,.10))
            if hangs==i and e>0: B.tube([p,p+Vector((.02,.01,.12)),p+Vector((.05,.0,.18))],.0025,"wire",5); continue
            B.tube([p,(p.x,p.y,top)],.004,"wire",6)
        tubeobj(f"{ev}_{i}",*(Rm@Vector((0,0,0))),L-.06,axis,ev,Zc,i in dead,-til if axis=="Y" else -til)
    for e in (-1,1): c=e*(W-.0); B.box((x+(c-.01 if axis=="X" else -.05),x+(c+.01 if axis=="X" else .05)),(y+(c-.01 if axis=="Y" else -.05),y+(c+.01 if axis=="Y" else .05)),(z+.03,z+.105),"teal",.002)
def lamps(Z):
    B=MX(); D={"B1":(2,),"B2":(0,),"B3":(),"B4":(1,),"B5":(),"ESC":(),"WEST":(0,)}
    for k,dd in D.items(): x=ct.BANKS[k][0]; bar(B,x,0,ct.BAR_Z,3.3 if k!="WEST" else 2.4,"Y",k+"_BAR",Z["UPPER" if k!="WEST" else "WEST"],CE+.05,dd,2 if k=="B1" else None)
    for (x,y,z,ev,lit) in A.TROFF:
        zc=Z["CONC" if z==SF else "UPPER"]; op=(abs(x-13.5)<.1 and y<0 and z==SF); n=f"{ev}_{'L' if y>0 else 'R'}{'s' if z==SF else 'g'}"
        for a,b,c,d in ((x-.62,x+.62,y-.32,y-.285),(x-.62,x+.62,y+.285,y+.32),(x-.62,x-.585,y-.32,y+.32),(x+.585,x+.62,y-.32,y+.32)): B.box((a,b),(c,d),(z-.008,z+.02),"whitemetal",.003)
        B.box((x-.6,x+.6),(y-.3,y+.3),(z+.10,z+.13),"reflector"); [B.quad([(x-.6,y+s*.3,z),(x+.6,y+s*.3,z),(x+.6,y+s*.3,z+.12),(x-.6,y+s*.3,z+.12)],"reflector") for s in (-1,1)]
        if op:                                                    # the cover hangs on its hinge, bare tubes
            tubeobj(n,x,y,z+.05,1.14,"X",ev,zc,n=2,sep=.09); T=MX(); T.quad([(-.58,0,0),(.58,0,0),(.58,.08,-.55),(-.58,.08,-.55)],"lens"); ob=T.obj("SHELL_lens_open",zc); ob.location=(x,y+.285,z-.01); ob["lit"]=0.0; ob["cath"]=0.0; continue
        T=MX(); T.add([(-.585,-.285,0),(.585,-.285,0),(.585,.285,0),(-.585,.285,0)],[(3,2,1,0)],"lens"); ob=T.obj("SHELL_"+n,zc); ob.location=(x,y,z+.004); ct.tag_lamp(ob,ev,"tube",.45 if z==SF else .35)
        if not lit: ob["ct_fate"]="dead"
    # mercury cans in the court: ring ceiling and ring soffit
    def can(name,x,y,z,ev,dead=False,r=.13):
        B.lathe([(r+.035,-.012),(r+.035,0),(r,0),(r,.0),(r,.0)],(x,y,z),m["whitemetal"],24); B.lathe([(r+.035,-.012),(r,-.012),(r-.01,.10),(r-.01,.16)],(x,y,z),m["reflector"],24); T=MX(); T.lathe([(0,-.05),(.035,-.045),(.052,-.01),(.04,.05),(.02,.09)],(0,0,0),M["merc"],16); ob=T.obj("SHELL_"+name,Z["COURT"]); ob.location=(x,y,z+.07); ct.tag_lamp(ob,ev,"mercury",1.0)
        if dead: ob["ct_fate"]="dead"
    for i in range(8): a=(i+.5)*math.pi/4; can(f"COURT_BAR_{i}",CX+7.45*math.cos(a),7.45*math.sin(a),CE,"COURT_BAR",i in (1,4,6))
    for s in (-1,1):
        for j,x in enumerate((-3.6,.6)): can(f"COURT_{'N' if s>0 else 'S'}_{j}",x,s*7.7,SF,"COURT_N" if s>0 else "COURT_S",(s,j)==(-1,1),.09)
    for i,(x,y,z) in enumerate(ct.EXIT_SIGNS):
        B.box((x-.035,x+.035),(y-.185,y+.185),(z-.115,z+.115),"black",.008); T=MX()
        for s in (-1,1): v=[(s*.037,-.17*s*-1,-.1),(s*.037,.17*s*-1,-.1),(s*.037,.17*s*-1,.1),(s*.037,-.17*s*-1,.1)]; T.add(v,[(0,1,2,3)],"exit",uv=[[(1,0),(0,0),(0,1),(1,1)]])
        ob=T.obj(f"SHELL_EXIT_{i+1:02d}",Z["UPPER" if i==0 else "WEST"]); ob.location=(x,y,z); ct.tag_lamp(ob,"ALWAYS","sign",.12); ob["ct_rgb"]=(1.0,.045,.012); [B.tube([(x,y+q,z+.11),(x,y+q,(CE if i==0 else SF)-.0)],.007,"alu",6) for q in (-.1,.1)]
    B.obj("SHELL_lamp_bodies",Z["UPPER"])

def rz(x): return ct.FOOD_ROOF_Z[0]+(ct.FOOD_ROOF_Z[1]-ct.FOOD_ROOF_Z[0])*(x-ct.FOOD_X[0])/(ct.FOOD_X[1]-ct.FOOD_X[0])
def food(Z):
    X0,X1=ct.FOOD_X; FY=ct.FOOD_Y; K=3.0; BH=7.9; OY,OZ=ct.FOOD_OPEN_Y,ct.FOOD_OPEN_Z; B,G,S=MX(),MX(),MX()
    F=MX(); F.add([(X0,-FY-K,Z1),(X1+K,-FY-K,Z1),(X1+K,FY+K,Z1),(X0,FY+K,Z1)],[(0,1,2,3)],"food"); F.obj("SHELL_floor_food",Z["FOOD"])
    B.box((X0-.03,X0+.05),(-OY,OY),(Z1-.02,Z1+.004),"brass",.001); B.box((X0,X1+K),(-FY-K,FY+K),(Z1-.45,Z1-.01),"conc")
    # wall with the opening: jambs, header, mural both sides
    for s in (-1,1):
        B.box((X0,X0+.2),(s*OY,s*(FY+K)),(Z1,rz(X0)+.1),"peach"); y0,y1=s*(OY+.02),s*FY; v=[(X0+.204,y0,Z1+.12),(X0+.204,y1,Z1+.12),(X0+.204,y1,rz(X0)-.35),(X0+.204,y0,rz(X0)-.35)]
        U=[(0,0),(1,0),(1,1),(0,1)] if s>0 else [(1,0),(0,0),(0,1),(1,1)]; B.add(v,[(0,1,2,3)],"mural",uv=[U]); B.box((X0-.02,X0+.23),(s*(OY-.03),s*(OY+.10)),(Z1,OZ),"brass" if False else "teal",.006); B.box((X0+.2,X0+.222),(s*(OY+.1),s*FY),(Z1,Z1+.12),"stone",.004)
        # fire door in it
        d0,d1=s*(FY-2.1),s*(FY-.95); B.box((X0+.2,X0+.235),(d0,d1),(Z1,Z1+2.12),"whitemetal",.004); B.box((X0+.225,X0+.25),(d0+s*.05,d1-s*.05),(Z1+.01,Z1+2.06),"teal",.004); B.tube([(X0+.30,d0+s*.12,Z1+1.0),(X0+.30,d1-s*.12,Z1+1.0)],.014,"alu",8); [B.box((X0+.24,X0+.31),(q-.03,q+.03),(Z1+.96,Z1+1.04),"alu",.004) for q in (d0+s*.14,d1-s*.14)]
        c=(d0+d1)/2; B.box((X0+.2,X0+.28),(c-.185,c+.185),(Z1+2.25,Z1+2.48),"black",.008); T=MX(); T.add([(0,-.17,-.1),(0,.17,-.1),(0,.17,.1),(0,-.17,.1)],[(0,1,2,3)],"exit",uv=[[(0,0),(1,0),(1,1),(0,1)]]); ob=T.obj(f"SHELL_EXIT_F{'L' if s>0 else 'R'}",Z["FOOD"]); ob.location=(X0+.284,c,Z1+2.365); ct.tag_lamp(ob,"ALWAYS","sign",.10); ob["ct_rgb"]=(1.0,.045,.012)
        if s<0: ob["ct_fate"]="dead"
        B.box((X0,X1+K),(s*(FY+K),s*(FY+K+.2)),(Z1,BH+.4),"cream"); B.poly([(X0+.2,s*FY),(X1+K,s*FY),(X1+K,s*(FY+K)),(X0+.2,s*(FY+K))][::1 if s>0 else -1],BH+.02,m["cream"],up=False)
    B.box((X0-.12,X0+.24),(-OY,OY),(OZ-.05,rz(X0)+.1),"cream",.01); B.box((X0-.135,X0+.255),(-OY,OY),(OZ+.06,OZ+.12),"turq",.004); B.box((X0-.135,X0+.255),(-OY,OY),(OZ-.02,OZ+.0),"brass",.003)
    B.box((X1+K,X1+K+.2),(-FY-K,FY+K),(Z1,BH+.4),"cream"); B.poly([(X1,-FY),(X1+K,-FY),(X1+K,FY),(X1,FY)],BH+.02,m["cream"],up=False)
    # bulkhead above the counters: panels 2.4 m, stripes, peeling
    def bulk(p,q,zt0,zt1,nrm):
        P,Q=Vector((*p,0)),Vector((*q,0)); L=(Q-P).length; n=round(L/2.4); d=(Q-P)/L; N=Vector((*nrm,0))
        for i in range(n):
            a,b=P+d*(L*i/n+.002),P+d*(L*(i+1)/n-.002); za=zt0+(zt1-zt0)*i/n; zb=zt0+(zt1-zt0)*(i+1)/n; o=N*R.gauss(0,.002); f=[(0,1,2,3)]; S.add([a+o+Vector((0,0,BH)),b+o+Vector((0,0,BH)),b+o+Vector((0,0,zb)),a+o+Vector((0,0,za))],f,"peach_f")
            for z,h,mt,t in ((BH-.03,.09,"teal",.03),(BH+.30,.16,"turq",.012),(BH+.50,.05,"mauve",.012),(BH+.60,.02,"brass",.016)): S.beam(a+N*(t/2)+Vector((0,0,z+h/2)),b+N*(t/2)+Vector((0,0,z+h/2)),t,h,mt,ch=.002)
            for k in range(3): c=a.lerp(b,(k+.5)/3)+N*.007+Vector((0,0,BH+1.0)); w=.30; S.add([c-d*w,c+d*w,c+Vector((0,0,.46))],[(0,1,2)],("mauve","turq","rose_lo")[(i+k)%3])
    for s in (-1,1): bulk((X0+.2,s*FY),(X1,s*FY),rz(X0),rz(X1),(0,-s))
    bulk((X1,-FY),(X1,FY),rz(X1),rz(X1),(-1,0)); B.quad([(X0,-FY-.1,rz(X0)+.12),(X0,FY+.1,rz(X0)+.12),(X0,FY+.1,rz(X0)+.12),(X0,-FY-.1,rz(X0)+.12)],"tar") if False else None
    # the mall's half sun, painted large on the end wall in 1983, seven rays over a horizon line
    def sun(yc,zc,R0):
        X=X1-.0095; q=lambda a,r:(X,yc+r*math.cos(a),zc+r*math.sin(a)); n=48
        S.add([(X,yc-R0,zc),(X,yc+R0,zc)]+[q(math.pi*k/n,R0) for k in range(1,n)],[tuple([0,1]+list(range(2,n+1)))[::-1]],"sun_f")
        for k in range(7):
            a=math.pi*(k+.5)/7; hw=.085*R0; r0,r1=1.22*R0,1.80*R0; c_,s_=math.cos(a),math.sin(a); S.add([(X,yc+r*c_-w*s_,zc+r*s_+w*c_) for r,w in ((r0,-hw),(r1,-hw),(r1,hw),(r0,hw))],[(0,1,2,3)[::-1]],"ray_f")
        for w,z0,h,mt in ((2.35*R0,-.13,.075,"ray_f"),(2.35*R0,-.26,.05,"sun_f")): S.add([(X,yc-w,zc+z0),(X,yc+w,zc+z0),(X,yc+w,zc+z0+h),(X,yc-w,zc+z0+h)],[(0,1,2,3)[::-1]],mt)
    sun(2.6,9.86,1.45)
    # roof: rafters every 4 m, purlins every 2 m, glazing bars every 1.333 m, three trusses
    sl=math.atan2(rz(X1)-rz(X0),X1-X0); un=Vector((-math.sin(sl),0,math.cos(sl))); to=lambda x,y,o=0.0: Vector((x,y,rz(x)))+un*o
    for i in range(7):
        y=-FY+4*i; B.beam(to(X0,y,-.10),to(X1,y,-.10),.02,.20,"teal",ch=.002); [B.beam(to(X0,y,o),to(X1,y,o),.11,.014,"teal",ch=.002) for o in (-.20,-.005)]
    for i in range(13): x=X0+2*i; B.beam(to(x,-FY,-.035),to(x,FY,-.035),.05,.07,"teal",up=tuple(un),ch=.003)
    for i in range(19): y=-FY+24/18*i; B.beam(to(X0,y,-.012),to(X1,y,-.012),.035,.04,"teal",up=tuple(un),ch=.002); B.beam(to(X0,y,.02),to(X1,y,.02),.05,.006,"alu",up=tuple(un))
    for x in (49.5,57.5):
        zt=rz(x)-.24; zb=zt-.75; [B.beam((x,-FY,z),(x,FY,z),.07,.07,"teal",ch=.004) for z in (zt,zb)]; n=20
        for i in range(n): y=-FY+24*i/n; B.beam((x,y,zb if i%2 else zt),(x,y+24/n,zt if i%2 else zb),.03,.03,"teal")
    for i in range(12):
        for j in range(18):
            x0,x1=X0+2*i,X0+2*i+2; y0,y1=-FY+24/18*j,-FY+24/18*(j+1); c=((x0+x1)/2,(y0+y1)/2); near=min(math.dist(c,h[:2])/h[2] for h in FHOLES); u=R.random(); st="gone" if near<.75 else "broken" if near<1.1 else "half" if u<.05 else "gone" if u<.065 else "broken" if u<.10 else "ok"
            pane(G,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],lambda a,b: to(a,b,.01),st)
    LB=MX()
    for k in ("F1","F2","F3"):
        x=ct.BANKS[k][0]
        for s in (-1,1): bar(LB,x,s*7.2,9.25,1.25,"X",f"{k}_{'N' if s>0 else 'S'}",Z["FOOD"],rz(x)-.05,(1,) if (k,s) in (("F2",1),("F3",-1)) else (),segs=2)
    LB.obj("SHELL_food_lampbodies",Z["FOOD"]); B.obj("SHELL_food_shell",Z["FOOD"]); S.obj("SHELL_food_bulkhead",Z["FOOD"]); G.obj("SHELL_food_glass",Z["FOOD"])

def west(Z):
    B,G=MX(),MX(); x=ct.ANCHOR_X; W=WEST_Y
    # travertine-like panels with brass joints, entrance recess, bronze doors, canopy
    ny,nz=6,10; pw=2*W/ny; ph=CE/nz
    for i in range(ny):
        for j in range(nz):
            y0,y1,z0,z1=-W+i*pw,-W+(i+1)*pw,j*ph,(j+1)*ph
            if z0<2.8 and 1<=i<=4: continue
            o=R.gauss(0,.002); B.box((x-.12,x+o),(y0+.003,y1-.003),(z0+.003,z1-.003),"stone2",.005)
    B.box((x-.14,x-.10),(-W,W),(2.8,CE),"brass"); e=pw*2; [B.box((x-1.2,x-.0),(s*e,s*(e+.06)),(0,2.9),"bronze",.004) for s in (-1,1)]; B.box((x-1.2,x),(-e,e),(2.82,2.9),"bronze"); shopfront(B,G,(x-1.1,-e),(x-1.1,e),0,2.82,1,"bronze",door=(e,4),kick=.2); grille(B,(x-1.0,-e),(x-1.0,e),0,2.82,0,1,"bronze"); B.quad([(x-3.4,-e-.4,0),(x-3.4,e+.4,0),(x-3.4,e+.4,3),(x-3.4,-e-.4,3)],"dark"); B.box((x-3.4,x),(-e-.4,e+.4),(-.05,-.003),"conc"); B.quad([(x-3.4,-e-.4,2.9),(x-3.4,e+.4,2.9),(x-1.2,e+.4,2.9),(x-1.2,-e-.4,2.9)],"dark"); [B.quad([(x-3.4,s*(e+.4),0),(x-1.2,s*(e+.4),0),(x-1.2,s*(e+.4),3),(x-3.4,s*(e+.4),3)],"dark") for s in (-1,1)]
    B.box((x-.02,x+1.15),(-e-.25,e+.25),(3.02,3.36),"bronze",.012); B.box((x-.0,x+1.17),(-e-.27,e+.27),(3.10,3.13),"brass",.004); B.box((x,x+1.05),(-e-.15,e+.15),(2.995,3.02),"whitemetal")
    for j,y in enumerate((-1.7,1.7)):
        T=MX(); T.add([(-.585,-.285,0),(.585,-.285,0),(.585,.285,0),(-.585,.285,0)],[(3,2,1,0)],"lens"); ob=T.obj(f"SHELL_WEST_{'S' if y<0 else 'N'}",Z["WEST"]); ob.location=(x+.62,y,2.99); ob.rotation_euler=(0,0,math.pi/2); ct.tag_lamp(ob,"WEST_S" if y<0 else "WEST_N","tube",.4)
        if j==0: ob["ct_fate"]="dead"
    B.obj("SHELL_anchor",Z["WEST"]); G.obj("SHELL_anchor_glass",Z["WEST"])
    f=bpy.data.fonts.load(r"{{FONTS}}/georgiab.ttf"); w=0; obs=[]
    return                                                       # 00:08: the name is SHOPS' script sign now, my block letters behind it read double
    for i,ch in enumerate(ct.ANCHOR):
        cu=bpy.data.curves.new("SHELL_let","FONT"); cu.body=ch; cu.font=f; cu.size=1.28; cu.extrude=.055; cu.bevel_depth=.008; cu.bevel_resolution=1; cu.resolution_u=4; o=bpy.data.objects.new("tmp",cu); Z["WEST"].objects.link(o); bpy.context.view_layer.update(); obs.append((o,o.dimensions.x))
    gap=.10; tot=sum(d for _,d in obs)+gap*(len(obs)-1); k=min(1.0,5.3/tot); s=0
    for i,(o,dx) in enumerate(obs):
        me=bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(M["letter"]); xs=[v.co.x for v in me.vertices]; mn=min(xs); [setattr(v.co,"x",v.co.x-mn) for v in me.vertices]; n=bpy.data.objects.new(f"SHELL_letter_{i}",me); Z["WEST"].objects.link(n); n.scale=(k,)*3
        yy=2.65*1-s*k; base=Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'X'); pos=Vector((x+.11,-tot*k/2+s*k,6.32))
        if i==6: base=Matrix.Rotation(math.pi/2-.25,4,'Z')@Matrix.Rotation(math.pi/2-.22,4,'X'); pos=Vector((x+.62,-tot*k/2+s*k-.2,3.37))        # the A lies on the canopy
        if i==3: base=Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Rotation(-.09,4,'Z')
        n.matrix_world=Matrix.Translation(pos)@base@Matrix.Scale(k,4); s+=dx+gap
def night(Z):
    """roofs, plant, trees and a mast outside the glass"""
    B=MX(); hole=[(41.0,-12.3),(66,-12.3),(66,12.3),(41.0,12.3)]; B.poly([(-60,-60),(110,-60),(110,60),(-60,60)],11.4 if False else 9.62,m["tar"],[offset_poly(SKY,-.3),hole,[(-18.9,.5),(-15.5,.5),(-15.5,3.25),(-18.9,3.25)]])
    for (x,y,w,d,h) in ((14,3,2.4,1.6,1.5),(24,-4,3,1.8,1.7),(33,4.5,2,2,1.2),(-14,-6,3,2,1.8),(70,-9,2.6,2,3.6),(71,7,3,2.4,4.2),(56,16,2.4,2,3.0),(48,-16.5,2.2,2.2,2.9)): B.box((x-w/2,x+w/2),(y-d/2,y+d/2),(9.62,9.62+h),"galv",.03); [B.box((x-w/2-.01,x+w/2+.01),(y-d/2-.01,y+d/2+.01),(9.7+k*.13,9.74+k*.13),"dark") for k in range(int(h/.13)-3)]
    for s in (-1,1): B.beam((68.8,s*14,9.7),(68.8,s*14,15),.5,.5,"tar")
    for i in range(26):                                           # bare tree crowns behind the roof line
        a=R.uniform(-.9,.9); r=R.uniform(16,30); x,y=66+r*math.cos(a)*.8,r*math.sin(a)*1.6; z=R.uniform(6,9)
        def grow(p,d,l,rad,k):
            q=p+d*l; B.tube([p,p.lerp(q,.5)+Vector((R.gauss(0,.06),R.gauss(0,.06),0))*l,q],[rad,rad*.8,rad*.62],"tar",4,cap=False)
            if k: [grow(q,(d+Vector((R.gauss(0,.45),R.gauss(0,.45),R.gauss(.1,.25)))).normalized(),l*R.uniform(.6,.85),rad*.6,k-1) for _ in range(3 if k>2 else 2)]
        grow(Vector((x,y,z)),Vector((0,0,1)),R.uniform(2.2,3.4),.13,4)
    x,y=96,22; [B.beam((x+a,y+b,8),(x+a*.3,y+b*.3,34),.10,.10,"tar") for a in (-1,1) for b in (-1,1)]; [B.beam((x-1+.02*k,y-1,8+k*1.8),(x+1-.02*k,y+1,9.8+k*1.8),.05,.05,"tar") for k in range(14)]
    T=MX(); T.lathe([(0,-.18),(.18,0),(0,.18)],(0,0,0),m["led"],10); ob=T.obj("SHELL_mast_light",Z["OUT"]); ob.location=(x,y,34.3); ct.tag_lamp(ob,"ALWAYS","led",.01); ob["ct_lamp"]=0
    B.obj("SHELL_night",Z["OUT"])
STEPS=[("railings",railings),("shopfronts",shopfronts),("skylight",skylight),("lamps",lamps),("food",food),("west",west),("night",night)]

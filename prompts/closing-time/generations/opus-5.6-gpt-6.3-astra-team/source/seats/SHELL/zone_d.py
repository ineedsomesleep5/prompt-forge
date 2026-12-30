"""upper galleries: what the tenants left behind. Behind dirty glass in the hero wide, open to view at f1185 to f1240"""
from kit import *
from zone_c import T3,m,ringtiles
Z1=ct.Z1
def bench(B,x,y,yaw,z,broken=None):
    Mx=T3(x,y,z,math.radians(yaw)); W=lambda p: tuple(Mx@Vector(p)); L=.92
    for k in range(5):
        yy=-.20+k*.10
        if k==broken: B.wood(W((-L,yy,.435)),W((.1,yy+.01,.43)),.085,.032,ch=.007); B.wood(W((-.2,yy-.28,.018)),W((.75,yy-.42,.018)),.085,.032,ch=.007); continue
        B.wood(W((-L,yy,.435+R.gauss(0,.002))),W((L,yy,.435+R.gauss(0,.002))),.085,.032,ch=.007)
    for s in (-.66,.66):
        B.beam(W((s,-.25,.405)),W((s,.25,.405)),.05,.028,"teal_lo",ch=.004); B.beam(W((s,-.2,.14)),W((s,.2,.14)),.02,.02,"teal_lo")
        for e in (-1,1): B.tube([W((s,e*.20,.40)),W((s,e*.17,.22)),W((s,e*.21,.03))],[.02,.017,.021],"teal_lo",8); B.box((-.035,.035),(-.035,.035),(0,.03),"teal_lo",.005,Mx@Matrix.Translation((s,e*.21,0)))
def bin_(B,x,y,z,tip=False):
    Mx=T3(x,y,z)@(Matrix.Rotation(R.uniform(0,6),4,'Z')@Matrix.Translation((0,0,.215))@Matrix.Rotation(math.pi/2,4,'X') if tip else Matrix())
    B.lathe([(.20,0),(.20,.03),(.215,.035),(.2155,.25),(.2135,.42),(.215,.60),(.215,.80),(.225,.81),(.225,.86),(.21,.875),(.185,.875),(.18,.70),(0,.68)],(0,0,0),m["binpaint"],32,M=Mx)
def cart(B,x,y,yaw,z):
    """the pushcart from the middle of every mall of 1988: oak box, two spoked wheels, striped awning that has let go at one corner"""
    Mx=T3(x,y,z,math.radians(yaw)); W=lambda p: tuple(Mx@Vector(p)); lx,ly=.80,.42
    B.box((-lx,lx),(-ly,ly),(.44,.50),"oak",.006,Mx); B.box((-lx,lx),(-ly,ly),(.80,.835),"oak",.006,Mx)
    for a,b,c,d in ((-lx,lx,-ly,-ly+.022),(-lx,lx,ly-.022,ly),(-lx,-lx+.022,-ly,ly),(lx-.022,lx,-ly,ly)): B.box((a,b),(c,d),(.50,.80),"oak",.003,Mx)
    for q in (-.4,0,.4): B.box((q-.012,q+.012),(-ly-.008,-ly),(.50,.80),"brass",.002,Mx); B.box((q-.012,q+.012),(ly,ly+.008),(.50,.80),"brass",.002,Mx)
    for sx in (-1,1):
        for sy in (-1,1): B.wood(W((sx*(lx-.04),sy*(ly-.04),.83)),W((sx*(lx-.04),sy*(ly-.04),2.02)),.045,.045,ch=.006)
    for h,w in ((1.18,.30),(1.50,.24)): B.box((-lx+.05,lx-.05),(ly-.06-w,ly-.06),(h,h+.02),"oak",.004,Mx)                    # two shelves
    for sy in (-1,1):                                             # wheels
        c=(-.34,sy*(ly+.07),.42); n=40; ring=[W((c[0]+.42*math.cos(6.2832*i/n),c[1],c[2]+.42*math.sin(6.2832*i/n))) for i in range(n+1)]; B.tube(ring,.018,"teal_lo",8,cap=False)
        for i in range(12): a=6.2832*i/12+.2; B.tube([W(c),W((c[0]+.41*math.cos(a),c[1],c[2]+.41*math.sin(a)))],.009,"teal_lo",6)
        B.tube([W((c[0],c[1]-.035,c[2])),W((c[0],c[1]+.035,c[2]))],.05,"brass",14)
    B.tube([W((-.34,-ly-.07,.42)),W((-.34,ly+.07,.42))],.014,"galv",8); [B.wood(W((.62,sy*.30,0)),W((.62,sy*.30,.45)),.05,.05,ch=.005) for sy in (-1,1)]
    for sy in (-1,1): B.wood(W((lx,sy*.24,.62)),W((lx+.42,sy*.24,.70)),.035,.035,ch=.006)
    B.tube([W((lx+.40,-.28,.70)),W((lx+.40,.28,.70))],.014,"brass",8)
    nx,ny=18,8                                                     # awning: ridge along x, two sides, stripes 9 cm, one corner down
    def P(i,j,sy):
        u=-lx-.10+(2*lx+.2)*i/nx; t=j/ny; yy=sy*t*(ly+.16); zz=2.34-.36*t-.035*math.sin(t*math.pi)*(1+.3*math.sin(i*1.05)); loose=max(0,(u-.35)/.55)*max(0,t-.35)/.65 if sy<0 else 0
        return W((u-.06*loose,yy+.20*loose,zz-.72*loose**1.3))
    for sy in (-1,1):
        for i in range(nx):
            v=[P(a,j,sy) for a in (i,i+1) for j in range(ny+1)]; f=[(j,j+1,ny+2+j,ny+1+j)[::(1 if sy<0 else -1)] for j in range(ny)]; B.add(v,f,"awn_r" if (i//2)%2 else "awn_c",smooth=True)
            if not (sy<0 and i>nx-6):                                # scalloped valance
                a,b=Vector(P(i,ny,sy)),Vector(P(i+1,ny,sy)); q=[a,b]+[b.lerp(a,k/4)-Vector((0,0,.10+.035*math.sin(math.pi*k/4))) for k in range(5)]; B.add(q,[tuple(range(7))[::sy]],"awn_r" if (i//2)%2 else "awn_c")
    B.tube([W((-lx-.08,0,2.33)),W((lx+.08,0,2.33))],.013,"galv",6); [B.wood(W((sx*(lx-.04),-ly+.04,2.0)),W((sx*(lx-.04),0,2.32)),.03,.03) for sx in (-1,1)]; [B.wood(W((sx*(lx-.04),ly-.04,2.0)),W((sx*(lx-.04),0,2.32)),.03,.03) for sx in (-1,1)]
def gallery(Z):
    B=MX()
    cart(B,30.6,-5.55,8,Z1); cart(B,18.6,5.65,176,Z1)
    bench(B,25.2,-6.30,0,Z1); bench(B,33.6,-6.25,2,Z1,broken=3); bench(B,24.4,6.32,-1,Z1,broken=1); bench(B,12.0,5.55,3,Z1)
    bin_(B,28.05,-6.55,Z1); bin_(B,21.0,6.55,Z1); bin_(B,14.4,-5.9,Z1,True)
    # a carpet roll, two fascia panels that leaned here since the last refit, one lens sheet
    for (x,y,L,r,a) in ((9.0,-6.76,2.5,.15,.012),):
        d=Vector((math.cos(a),math.sin(a),0)); p=Vector((x,y,Z1+r)); B.tube([p,p+d*L*.5+Vector((0,0,-.004)),p+d*L],r,"awn_r",20); B.lathe([(.045,.001),(.045,.012),(.06,.012),(.06,.001)],(0,0,0),m["kraft"],16,M=Matrix.Translation(p-d*.001)@Matrix.Rotation(-math.pi/2,4,'Y'))
    for i,(x,w,h,mt) in enumerate(((26.95,.72,1.75,"cream_lo"),(27.02,.60,1.45,"rose_lo"))): B.box((-.012,.012),(-w/2,w/2),(0,h),mt,.002,T3(x+i*.1,-6.62+i*.0,Z1,math.pi/2)@Matrix.Rotation(-.17-.03*i,4,'Y'))
    B.obj("SHELL_gallery",Z["UPPER"])
def palmring(Z):
    """mosaic ring, precast rim and pebble bed around TABLE's drum under the neon palm"""
    B=MX(); c=ct.PALM; r0=.622
    ringtiles(B,c,r0,Z1+.075,Z1+.455,.0465,"tile_pool",alt=lambda i,j: "tile_r" if j==6 else "tile_w" if j==5 and i%3 else "tile_t" if (i//3+j)%5==0 else None)
    B.lathe([(r0-.035,0),(r0-.035,.075),(r0-.06,.08)],(*c,Z1),m["black"],64,smooth=False)
    n=9
    for i in range(n):
        a0,a1=2*math.pi*(i+.012)/n,2*math.pi*(i+.988)/n; o=R.gauss(0,.002); q=8; v=[];f=[]; pr=[(.488,.462),(.482,.475),(.482,.520),(.492,.532),(r0+.028,.532),(r0+.040,.520),(r0+.040,.474),(r0+.030,.462)]
        for k in range(q+1): a=a0+(a1-a0)*k/q; v+=[(c[0]+r*math.cos(a),c[1]+r*math.sin(a),Z1+z+o) for r,z in pr]
        P=len(pr)
        for k in range(q):
            for p in range(P): f.append((k*P+p,(k+1)*P+p,(k+1)*P+(p+1)%P,k*P+(p+1)%P))
        f+=[tuple(range(P)),tuple(range(q*P,q*P+P))[::-1]]; B.add(v,f,"stone")
    B.lathe([(.50,.415),(.35,.425),(.18,.432),(0,.435)],(*c,Z1),m["black"],40,smooth=False)
    for _ in range(900):                                          # washed pebbles, grey with dust, a few white ones
        a=R.random()*6.2832; rr=.485*math.sqrt(R.random()); s_=R.uniform(.007,.017); M_=Matrix.Translation((c[0]+rr*math.cos(a),c[1]+rr*math.sin(a),Z1+.434-rr*.03+R.random()*.012))@Matrix.Rotation(R.random()*6,4,'Z')@Matrix.Rotation(R.gauss(0,.4),4,'X')
        h=[(1.25,0,0),(.55,.85,.1),(-.5,.9,0),(-1.2,.05,.1),(-.6,-.8,0),(.6,-.85,.05)]; v=[M_@Vector((x*s_,y*s_,z*s_)) for x,y,z in h]+[M_@Vector((x*s_*.55,y*s_*.55,.62*s_)) for x,y,z in h]
        B.add(v,[(k,(k+1)%6,6+(k+1)%6,6+k) for k in range(6)]+[tuple(range(6,12))],R.choice(("sand","stone","stone","conc","cream_lo")),smooth=True)
    for _ in range(14): a=R.random()*6.28; rr=R.uniform(.12,.42); B.lathe([(.0105,0),(.0105,.0015),(0,.0015)],(0,0,0),m[R.choice(("copper","nickel"))],12,M=Matrix.Translation((c[0]+rr*math.cos(a),c[1]+rr*math.sin(a),Z1+.455))@Matrix.Rotation(R.gauss(0,.3),4,'X'),smooth=False)
    B.obj("SHELL_palm_ring",Z["FOOD"])
def ledge(Z):
    """what falls on the edge below the glass and is never swept: tile crumbs, paint flakes, grit, screws, one can"""
    B=MX(); segs=[(p,q,d,n) for p,q,d,n,i in seg_iter(VOID,True,.6) if not(abs(p.x-ct.LANDING_X[0])<.01 and max(abs(p.y),abs(q.y))<1.9)]
    def bit(x,y,z,s,h,mat,top=None,flat=.35,curl=0.0):
        k=R.randint(5,8); a0=R.random()*6.28; e=R.uniform(.5,1); M_=Matrix.Translation((x,y,z+h/2+.0005))@Matrix.Rotation(R.random()*6.28,4,'Z')@Matrix.Rotation(R.gauss(0,flat*.22),4,'X')
        r=[s*R.uniform(.6,1.1) for _ in range(k)]; P=[(r[i]*math.cos(a0+6.2832*i/k),e*r[i]*math.sin(a0+6.2832*i/k)) for i in range(k)]
        lo=[M_@Vector((u*.94,w*.94,-h/2+curl*(u*u)/max(s,1e-4))) for u,w in P]; hi=[M_@Vector((u,w,h/2+curl*(u*u)/max(s,1e-4))) for u,w in P]
        B.add(lo+hi,[tuple(range(k))[::-1]]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],mat); B.add(hi,[tuple(range(k))],top or mat)
    for p,q,d,n in segs:
        dens=max(0,R.gauss(.55,.55))+(1.6 if R.random()<.13 else 0); L=(q-p).length
        def at(tight=1.0):
            o=-.076+min(.185,R.expovariate(1/.050*tight)); c=p+d*(R.random()*L)+n*o; return c.x,c.y,Z1
        for _ in range(int(26*dens)): x,y,z=at(); s=R.uniform(.0015,.0045); bit(x,y,z,s,s*1.1,R.choice(("fibre","conc","cream_lo","fibre")),flat=1)
        for _ in range(int(9*dens)): x,y,z=at(.8); bit(x,y,z,R.uniform(.004,.016),.0006,R.choice(("cream_lo","cream_lo","rose_lo","peach_lo")),curl=R.uniform(.05,.35))
        for _ in range(int(3.2*dens)): x,y,z=at(.7); s=R.uniform(.010,.030); bit(x,y,z,s,R.uniform(.007,.013),"fibre",R.choice(("cream_lo","fibre")),flat=.8)
        if R.random()<.05: x,y,z=at(.6); B.tube([(x,y,z+.003),(x+R.uniform(-.03,.03),y+.012,z+.003)],.0022,"galv",6)
    x,y=33.15,-(VY-.035); ax=Matrix.Translation((x,y,Z1+.033))@Matrix.Rotation(.35,4,'Z')@Matrix.Rotation(math.pi/2,4,'Y')
    B.lathe([(0,.004),(.024,.002),(.0325,.012),(.033,.05),(.0318,.066),(.033,.082),(.033,.108),(.027,.119),(.026,.121),(0,.118)],(0,0,0),m["alu"],28,M=ax)
    B.obj("SHELL_ledge",Z["UPPER"])
def banners(Z):
    """THANK YOU EASTLIGHT / FINAL DAYS / Always something on.: cloth on rods in the void of the concourse, readable from both ends"""
    CE_=ct.CEIL
    for k,(x,y,zt,w,L,tilt,tw,amp) in enumerate(((19.5,-2.25,8.42,.65,2.45,.012,.05,1.0),(19.5,2.25,8.46,.65,2.45,-.018,-.07,1.1),(11.5,2.35,8.30,.65,2.45,-.86,.16,1.9))):
        Q=random.Random(91+k*7); B=MX(); nu,nv=52,84; ph=[Q.uniform(0,6.28) for _ in range(6)]; fr=[Q.uniform(.85,1.15) for _ in range(6)]; ca,sa=math.cos(tilt),math.sin(tilt); piv=(x,y+(w if tilt<-.3 else 0),zt) if abs(tilt)>.3 else (x,y,zt); o=-w if abs(tilt)>.3 else 0
        rod=lambda u:(piv[0],piv[1]+(u*w+o)*ca,piv[2]+(u*w+o)*sa) if abs(tilt)<=.3 else (piv[0],piv[1]+(u*w-w)*ca,piv[2]+(u*w-w)*-sa*-1)
        tear=[max(0,Q.gauss(0,.006)) for _ in range(nu+1)]; e0=Q.uniform(-.2,.6)
        for i in range(nu+1): uu=i/nu*2-1; tear[i]+=.055*max(0,1-abs(uu-e0)/.10)+(.035*max(0,abs(uu)-.86)/.14)
        P=[]
        for j in range(nv+1):
            for i in range(nu+1):
                u=i/nu*2-1; t=j/nv*(1-tear[i]); rx,ry,rz_=rod(u); a=(.006+.050*t**1.15)*amp
                d=a*(math.sin(u*4.6*fr[0]+ph[0]+.7*t)+.55*math.sin(u*8.9*fr[1]+ph[1]-1.1*t)+.22*math.sin(u*17*fr[2]+ph[2]+2.2*t))+.035*math.sin(math.pi*t)*math.sin(ph[3])+.09*t**3*max(0,abs(u)-.78)/.22*(1 if math.sin(ph[4])>0 else -1)
                yy=ry-u*w*.05*t*amp; th=tw*t; cx=x; P.append((cx+d*math.cos(th)-(yy-y)*math.sin(th)*.6,yy+d*math.sin(th),rz_-t*L*(1-.012*amp*t)-.006*amp*abs(d)/.05*t))
        n=nu+1; F=[];U0=[];U1=[]
        for j in range(nv):
            for i in range(nu):
                F.append((j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i)); q=[]
                for a_,b_ in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)): q.append((a_/nu,1-b_/nv*(1-tear[a_])))
                U0.append([(1-p,v_) for p,v_ in q]); U1.append(q)
        mt=f"banner{k}"; B.add([(p[0]-.0012,p[1],p[2]) for p in P],F,mt,smooth=True,uv=U0); B.add([(p[0]+.0012,p[1],p[2]) for p in P],[f[::-1] for f in F],mt,smooth=True,uv=[q[::-1] for q in U1])
        a,b=Vector(rod(-1.06)),Vector(rod(1.06)); B.tube([a,b],.0125,"alu",10); [B.lathe([(0,-.012),(.017,-.008),(.017,.008),(0,.012)],tuple(e),m["brass"],10) for e in (a,b)]
        up=[(rod(-.92),1)] if False else [(rod(-.92),abs(tilt)<.3),(rod(.92),True)]
        for (e,ok) in up:
            if ok: B.tube([e,(e[0],e[1],CE_-.02)],.0022,"galv",5)
            else: pts=[Vector((e[0]+.02,y-w*.92,CE_-.02))]; [pts.append(pts[-1]+Vector((Q.gauss(0,.02),Q.gauss(0,.02),-.055))) for _ in range(9)]; B.tube(pts,.0022,"galv",5)       # the wire that let go
        B.obj(f"SHELL_BANNER_{k+1}",Z["UPPER"])
def westlight(Z):
    """broken rooflight over the west wing: from f0700 a moon shaft crosses the black front of Halloran's behind the clock (hero wide). Before that a lid of the original tiles closes it"""
    import bmesh
    from zone_b import showkeys,pane
    x0,x1,y0,y1=-18.6,-15.6,.6,3.0; L=MX()
    for nm in ("SHELL_ceiling_tiles","SHELL_ceiling_grid"):
        ob=bpy.data.objects[nm]; lid=ob.copy(); lid.data=ob.data.copy(); lid.name="SHELL_westlid_"+nm.split("_")[-1]; Z["WEST"].objects.link(lid)
        for o,inside_ in ((ob,False),(lid,True)):
            bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); kill=[]
            for f in bm.faces:
                c=o.matrix_world@f.calc_center_median(); isin=c.z>9.2 and x0+.02<c.x<x1-.02 and y0+.02<c.y<y1-.02
                if isin!=inside_: kill.append(f)
            bmesh.ops.delete(bm,geom=kill,context="FACES"); print("westlight",o.name,"faces left",len(bm.faces)); bm.to_mesh(o.data); bm.free()
        showkeys(lid,off_from=700)
    L.quad([(-20.05,1.15,11.04),(-20.05,4.0,11.04),(-16.5,4.0,11.04),(-16.5,1.15,11.04)],"deck"); L.quad([(-19.0,.4,9.63),(-15.4,.4,9.63),(-15.4,3.35,9.63),(-19.0,3.35,9.63)],"tar"); showkeys(L.obj("SHELL_westlid_roof",Z["WEST"]),off_from=700)
    B,G=MX(),MX()
    for a,b in (((x0-.06,x0+.03),(y0-.06,y1+.06)),((x1-.03,x1+.06),(y0-.06,y1+.06)),((x0+.03,x1-.03),(y0-.06,y0+.03)),((x0+.03,x1-.03),(y1-.03,y1+.06))): B.box(a,b,(9.33,9.70),"cream",.006)
    nx=5; w=(x1-x0)/nx; ym=(y0+y1)/2
    for i in range(1,nx): B.box((x0+i*w-.022,x0+i*w+.022),(y0,y1),(9.64,9.71),"teal",.003)
    B.box((x0,x1),(ym-.022,ym+.022),(9.63,9.70),"teal",.003)
    S=["ok","gone","gone","broken","gone","broken","gone","gone","gone","half"]
    for i in range(nx):
        for j in range(2):
            ya,yb=(y0,ym) if j==0 else (ym,y1); pane(G,[(x0+i*w,ya),(x0+(i+1)*w,ya),(x0+(i+1)*w,yb),(x0+i*w,yb)],lambda x,y: Vector((x,y,9.715)),S[i*2+j])
    showkeys(B.obj("SHELL_westlight",Z["WEST"]),on_from=700); showkeys(G.obj("SHELL_westlight_glass",Z["WEST"]),on_from=700)
def spill(Z):
    """soil that came out of the planters, with crumbs, and plaster crumbs along the wall foot beside the escalators: 7 to 12 m from the ride"""
    B=MX()
    def crumb(x,y,s,mat,h=.7):
        k=R.randint(5,7); a0=R.random()*6.28; r=[s*R.uniform(.55,1.1) for _ in range(k)]; lo=[(x+r[j]*math.cos(a0+6.2832*j/k),y+r[j]*math.sin(a0+6.2832*j/k),.0004) for j in range(k)]; hh=s*h*R.uniform(.6,1.2); hi=[(x+(p[0]-x)*.62+R.gauss(0,s*.08),y+(p[1]-y)*.62,hh*R.uniform(.8,1.1)) for p in lo]
        B.add(lo+hi,[(j,(j+1)%k,k+(j+1)%k,k+j) for j in range(k)]+[tuple(range(k,2*k))],mat)
    for i,(px,py) in enumerate(ct.PALMS):
        a={4:-2.2,5:2.5}.get(i,math.atan2(-py,CX-px)+R.uniform(-.6,.6)); big=1.0 if i>3 else .75
        cx,cy=px+.60*math.cos(a),py+.60*math.sin(a); ux,uy=math.cos(a),math.sin(a); nr,na=9,44; V=[];F=[]; ph=[R.uniform(0,6.28) for _ in range(5)]
        rad=[(.30+.07*math.sin(2*t+ph[0])+.05*math.sin(5*t+ph[1])+.03*math.sin(11*t+ph[2])+.02*math.sin(19*t+ph[3]))*big for t in (6.2832*j/na for j in range(na))]
        for r_ in range(nr+1):
            for j in range(na):
                t=6.2832*j/na; rr=rad[j]*r_/nr; lx,ly=rr*math.cos(t)*1.15,rr*math.sin(t)*1.45; w=1-r_/nr; V.append((cx+lx*ux-ly*uy,cy+lx*uy+ly*ux,.0006+.034*big*w**1.3*(1+.35*math.sin(9*lx/.3+ph[4])*math.sin(8*ly/.3+ph[1]))+(R.uniform(0,.004) if r_<nr else 0)))
        F=[(r_*na+j,(r_+1)*na+j,(r_+1)*na+(j+1)%na,r_*na+(j+1)%na) for r_ in range(nr) for j in range(na)]; B.add(V,F,"soil",smooth=True)
        for _ in range(int(420*big)):
            t=R.random()*6.2832; rr=.30*big*(.75+R.expovariate(1/.55)); lx,ly=rr*math.cos(t)*1.15,rr*math.sin(t)*1.45; x,y=cx+lx*ux-ly*uy,cy+lx*uy+ly*ux
            if math.hypot(x-px,y-py)<.51: continue
            crumb(x,y,min(.022,.003+R.expovariate(1/.0045)),R.choice(("soil","soil","soil","fibre")))
    for x0,x1,y,sg in ((29.6,41.0,5.90,-1),(29.6,41.0,-5.90,1)):
        for _ in range(420):
            c=R.gauss(0,.5); x=R.uniform(x0,x1);
            if 32.2<x<34.3 and y>0: continue
            crumb(x,y+sg*min(.5,R.expovariate(1/.07)),min(.03,.004+R.expovariate(1/.006)),R.choice(("cream_lo","fibre","cream_lo","conc")),.5)
    B.obj("SHELL_spill",Z["ESC"])
STEPS=[("ledge",ledge),("banners",banners),("gallery",gallery),("palmring",palmring),("westlight",westlight),("spill",spill)]

"""court furniture, back wall, corridors, technical things"""
from kit import *; from kit import _a,_h,_v,_vh
import json
SF,CE,Z1=ct.SOFFIT,ct.CEIL,ct.Z1; m=M; XE=ct.CONC_X[1]
def T3(x,y,z,yaw=0.0): return Matrix.Translation((x,y,z))@Matrix.Rotation(yaw,4,'Z')
def ringtiles(B,c,r,z0,z1,size,mat,inward=False,alt=None,miss=.03):
    n=max(8,int(2*math.pi*r/size)); k=max(1,round((z1-z0)/size)); w=2*math.pi*r/n; h=(z1-z0)/k
    B.lathe([(r-.004 if not inward else r+.004,z0),(r-.004 if not inward else r+.004,z1)],(*c,0),m["grout"],n)
    for i in range(n):
        for j in range(k):
            if R.random()<miss: continue
            a=2*math.pi*i/n; Mx=Matrix.Translation((c[0]+r*math.cos(a),c[1]+r*math.sin(a),z0+(j+.5)*h))@Matrix.Rotation(a+(math.pi if inward else 0),4,'Z')@Matrix.Rotation(R.gauss(0,.006),4,'Y'); B.box((0,.007),(-w/2+.0015,w/2-.0015),(-h/2+.0015,h/2-.0015),(alt(i,j) if alt else None) or mat,.0012,Mx)
def fountain(Z):
    B=MX(); F=ct.FOUNTAIN; R0=ct.FOUNTAIN_R; c=F
    ringtiles(B,c,R0-.05,.0,.375,.094,"tile_pool",alt=lambda i,j: "tile_t" if j==3 or (j==1 and i%4==0) else "tile_w" if (i+j)%7==0 else None)
    n=14
    for i in range(n):                                            # precast coping, mitred pieces with open joints
        a0,a1=2*math.pi*(i+.012)/n,2*math.pi*(i+.988)/n; o=R.gauss(0,.0025); q=8; v=[];f=[]
        prof=[(R0-.36,.375),(R0-.37,.39),(R0-.37,.435),(R0-.355,.45),(R0-.015,.45),(R0,.435),(R0,.39),(R0-.01,.375)]
        for k in range(q+1): a=a0+(a1-a0)*k/q; v+=[(c[0]+r*math.cos(a),c[1]+r*math.sin(a),z+o) for r,z in prof]
        P=len(prof)
        for k in range(q):
            for p in range(P): f.append((k*P+p,(k+1)*P+p,(k+1)*P+(p+1)%P,k*P+(p+1)%P))
        f+=[tuple(range(P)),tuple(range(q*P,q*P+P))[::-1]]; B.add(v,f,"stone")
    ri=R0-.36; ringtiles(B,c,ri,.10,.375,.055,"tile_pool",True,alt=lambda i,j: "tile_t" if j==4 else "tile_w" if (i*3+j)%11==0 else None)
    B.lathe([(0,.10),(ri,.10)],(*c,0),m["pool"],48,smooth=False)
    for r,z0,z1 in ((.62,.10,.50),(.36,.50,.82)): ringtiles(B,c,r,z0,z1-.045,.055,"tile_pool",alt=lambda i,j: "tile_t" if j%6==5 else None); B.lathe([(r-.02,z1-.045),(r+.035,z1-.045),(r+.04,z1-.03),(r+.03,z1),(0,z1)],(*c,0),m["stone"],48,smooth=False)
    B.lathe([(.05,.82),(.05,.95),(.075,.97),(.075,1.0),(.03,1.02),(.03,1.10),(0,1.10)],(*c,0),m["brass"],20)
    for i in range(8): a=2*math.pi*i/8; B.tube([(c[0]+.2*math.cos(a),c[1]+.2*math.sin(a),.82),(c[0]+.2*math.cos(a),c[1]+.2*math.sin(a),.93+(R.gauss(0,.01)))],.012,"brass",8)
    for i in range(16): a=2*math.pi*i/16+.1; B.tube([(c[0]+.8*math.cos(a),c[1]+.8*math.sin(a),.10),(c[0]+.8*math.cos(a),c[1]+.8*math.sin(a),.34),(c[0]+.77*math.cos(a),c[1]+.77*math.sin(a),.37)],.008,"brass",6)
    for i in range(420):                                          # coins: on the floor of the bowl, some on the steps
        k=R.random(); a=R.random()*6.283; r=math.sqrt(R.uniform(.68**2,1.2**2)) if k<.86 else R.uniform(.40,.60); z=.1005 if k<.86 else .5005; x,y=c[0]+r*math.cos(a),c[1]+r*math.sin(a); s=R.choice((.0095,.0095,.0105,.012,.009)); Mx=Matrix.Translation((x,y,z+R.random()*.0015))@Matrix.Rotation(R.gauss(0,.06),4,'X')@Matrix.Rotation(R.random()*6,4,'Z'); B.lathe([(s,0),(s,.0014),(s*.9,.0017),(s*.88,.0013),(0,.0013)],(0,0,0),m["copper"] if s==.0095 else m["nickel"],12,M=Mx,smooth=False)
    ev={e["id"]:e["pos"] for e in ct.events()}
    for i in (1,2,3):
        x,y,z=ev[f"FOUNTAIN_{i:02d}"]; B.lathe([(.085,.10),(.085,z-.05),(.092,z-.045),(.092,z-.02),(.075,z-.02)],(x,y,0),m["brass"],24); [B.tube([(x+.084*math.cos(a),y+.084*math.sin(a),z-.02),(x+.084*math.cos(a),y+.084*math.sin(a),z-.012)],.006,"brass",6) for a in (0.4,2.5,4.6)]
        T=MX(); T.lathe([(.074,0),(.05,.010),(0,.014)],(0,0,0),m["poolgreen" if i==2 else "poollamp"],24); ob=T.obj(f"SHELL_FOUNTAIN_{i:02d}",Z["COURT"]); ob.location=(x,y,z-.022); ct.tag_lamp(ob,f"FOUNTAIN_{i:02d}","halogen",2.0); ob["ct_rgb"]=(.12,1.0,.30) if i==2 else (1.0,.80,.52)
        T=MX(); na=36; dx,dy=x-c[0],y-c[1]; ring=[]                    # glow in the water: a disc just under the skin, cut off at the bowl wall
        for k in range(na):
            a=2*math.pi*k/na; b=dx*math.cos(a)+dy*math.sin(a); ring.append((math.cos(a),math.sin(a),min(1.45,-b+math.sqrt(max(0,b*b-dx*dx-dy*dy+(ri-.004)**2)))))
        v=[(0,0,0)]+[(q*r_*u,q*r_*w,0) for q in (.12,.3,.6,1.0) for u,w,r_ in ring]; fs=[(0,1+k,1+(k+1)%na) for k in range(na)]+[(1+j*na+k,1+(j+1)*na+k,1+(j+1)*na+(k+1)%na,1+j*na+(k+1)%na) for j in range(3) for k in range(na)]
        T.add(v,fs,"poolglow_g" if i==2 else "poolglow",smooth=True); ob=T.obj(f"SHELL_POOLGLOW_{i:02d}",Z["COURT"]); ob.location=(x,y,.3115-.0015*i); ct.tag_lamp(ob,f"FOUNTAIN_{i:02d}","halogen",1.0); ob["ct_lamp"]=0; ob["ct_rgb"]=(.12,1.0,.30) if i==2 else (1.0,.80,.52)
    B.obj("SHELL_fountain",Z["COURT"]); W=MX(); W.lathe([(0,.315),(ri+.004,.315)],(*c,0),m["bowlwater"],48,smooth=False); W.obj("SHELL_fountain_water",Z["COURT"])
def planters(Z):
    B=MX()
    for i,(x,y) in enumerate(ct.PALMS):
        o=R.gauss(0,.02); B.lathe([(.50,0),(.50,.05),(.535,.07),(.60,.30),(.655,.52),(.70,.535),(.70,.60),(.69,.615),(.60,.615),(.595,.60),(.59,.46)],(x,y,0),m["stone"],40); ringtiles(B,(x,y),.622,.36,.46,.09,"tile_t",miss=.08); n=36
        B.poly([(x+.595*math.cos(2*math.pi*k/n),y+.595*math.sin(2*math.pi*k/n)) for k in range(n)],.40,'dark')
    x,y=ct.TREE; r=ct.TREE_PLANTER_R; pts=[(x+r*math.cos(math.pi/8+i*math.pi/4),y+r*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)]
    for i in range(8):                                            # octagon, one side pushed out by the roots
        p,q=Vector(pts[i]),Vector(pts[(i+1)%8]); d=(q-p).normalized(); nn=Vector((d.y,-d.x)); push=.045 if i==2 else 0.0
        p2,q2=p+nn*(push*.2),q+nn*push; tiles(B,tuple(p2),tuple(q2),.0,.45,.112,"tile_w",accent=lambda a,b,k,mm: "tile_r" if b==mm-1 else "tile_t" if (b==1 and a%2) else None,dmg=.25 if i==2 else .05,side=-1); B.beam((*(p2-nn*.06),.225),(*(q2-nn*.06),.225),.11,.45,"conc")
        a,b=p2-nn*.13,q2-nn*.13; [B.wood((*(a+nn*(.058+k*.105)),.478+(.012 if i==2 else 0)),(*(b+nn*(.058+k*.105)),.478+(.02 if i==2 else 0)),.098,.04,ch=.006) for k in range(2)]
    B.poly([(x+1.12*math.cos(2*math.pi*k/24),y+1.12*math.sin(2*math.pi*k/24)) for k in range(24)],.36,'dark')
    B.obj("SHELL_planters",Z["COURT"])
COLS=[(3.95,4.85),(3.95,-4.85),(-4.9,6.7),(-4.9,-6.7)]
def columns(Z):
    B=MX(); n=16; r=.27
    for ci,(x,y) in enumerate(COLS):
        B.lathe([(r+.05,0),(r+.05,.10),(r+.03,.13),(r+.005,.135)],(x,y,0),m["stone"],32); B.lathe([(r-.03,.13),(r-.03,SF)],(x,y,0),m["dark"],16,smooth=False)
        for z0,z1 in ((.14,1.42),(1.43,2.72),(2.73,4.0)):
            for i in range(n):
                if (ci,i) in ((1,5),) and z0<1: continue
                a=2*math.pi*(i+.5)/n; w=2*r*math.tan(math.pi/n)-.003; Mx=Matrix.Translation((x+(r+R.gauss(0,.0008))*math.cos(a),y+(r)*math.sin(a),0))@Matrix.Rotation(a+R.gauss(0,.006),4,'Z')@Matrix.Rotation(R.gauss(0,.0012),4,'Y'); B.quad([Mx@Vector(p) for p in ((0,-w/2,z0),(0,w/2,z0),(0,w/2,z1),(0,-w/2,z1))],"mirror")
        for z in (1.425,2.725): B.lathe([(r+.002,z-.012),(r+.008,z-.010),(r+.008,z+.010),(r+.002,z+.012)],(x,y,0),m["brass"],32)
        B.lathe([(r+.002,4.0),(r+.03,4.01),(r+.03,4.09),(r+.06,4.11),(r+.06,SF+.01)],(x,y,0),m["cream_lo"],32)
    B.obj("SHELL_columns",Z["COURT"])
def furniture(Z):
    B=MX()
    for bi,(x,y,yaw) in enumerate(ct.BENCHES):
        Mx=T3(x,y,0,math.radians(yaw)); W=lambda p: tuple(Mx@Vector(p)); L=.92
        for k in range(5):
            yy=-.20+k*.10; dz=0.0
            if (bi,k)==(2,1): B.wood(W((-L,yy,.435)),W((-.05,yy,.425)),.085,.032,ch=.007); B.wood(W((.12,yy+.01,.30)),W((L,yy,.435)),.085,.032,ch=.007); continue
            B.wood(W((-L,yy+R.gauss(0,.002),.435+R.gauss(0,.002))),W((L,yy+R.gauss(0,.002),.435+R.gauss(0,.002))),.085,.032,ch=.007)
        for s in (-.66,.66):
            B.beam(W((s,-.25,.405)),W((s,.25,.405)),.05,.028,"teal_lo",ch=.004); [B.tube([W((s,e*.20,.40)),W((s,e*.17,.22)),W((s,e*.21,.03))],[.02,.017,.021],"teal_lo",8) for e in (-1,1)]; [B.box((-.035,.035),(-.035,.035),(0,.03),"teal_lo",.005,Mx@Matrix.Translation((s,e*.21,0))) for e in (-1,1)]; B.beam(W((s,-.2,.14)),W((s,.2,.14)),.02,.02,"teal_lo"); [B.lathe([(0,.003),(.006,.002),(.007,0)],(0,0,0),m["alu"],8,M=Mx@Matrix.Translation((s,-.20+k*.10,.4515))) for k in range(5)]
    x,y=ct.DIRECTORY; Mx=T3(x,y,0,math.radians(150)); D=MX()             # face looks to -X and a little to +Y
    B.box((-.10,.10),(-.60,.60),(.0,.12),"stone",.008,Mx); B.box((-.08,.08),(-.56,.56),(.12,.30),"black",.004,Mx); B.box((-.085,.085),(-.58,.58),(.30,2.20),"teal_lo",.012,Mx); B.box((-.095,.095),(-.60,.60),(2.20,2.24),"brass",.004,Mx)
    for s in (-1,1):
        q=[(s*.0875,-.50*s,.42),(s*.0875,.50*s,.42),(s*.0875,.50*s,2.10),(s*.0875,-.50*s,2.10)]; s>0 or B.add([Mx@Vector(p) for p in q],[(0,1,2,3)],"directory",uv=[[(0,.0),(1,.0),(1,1),(0,1)]]); [B.box((s*.086-.006,s*.086+.010 if s>0 else s*.086+.006),(a,b),(c,d),"alu",.002,Mx) for a,b,c,d in ((-.52,.52,.40,.425),(-.52,.52,2.095,2.12),(-.52,-.498,.40,2.12),(.498,.52,.40,2.12))]
    # the side that looks into the court is a light box and wakes with the court bank (f173), when the camera is about to pass it
    T=MX(); T.add([(-.50,0,-.84),(.50,0,-.84),(.50,0,.84),(-.50,0,.84)],[(0,1,2,3)],"dirlit",uv=[[(0,0),(1,0),(1,1),(0,1)]]); ob=T.obj("SHELL_DIRECTORY",Z["COURT"]); ob.location=Mx@Vector((.0885,0,1.26)); ob.rotation_euler=(0,0,math.radians(240)); ob.data.uv_layers.active=ob.data.uv_layers["uv"]; ob.data.uv_layers["uv"].active_render=True; ct.tag_lamp(ob,"COURT_S","sign",.40); ob["ct_rgb"]=(1.0,.86,.62); ob["ct_lamp"]=0
    G=MX(); [G.add([Mx@Vector(p) for p in ((s*.098,-.50*s,.42),(s*.098,.50*s,.42),(s*.098,.50*s,2.10),(s*.098,-.50*s,2.10))],[(0,1,2,3)],"shopglass") for s in (-1,1)]
    # bins with sand trays
    for (bx,by) in ((2.0,4.95),(8.25,-5.25),(19.2,5.35),(24.65,-5.4),(-6.0,-6.4)):
        a=R.uniform(-.6,.6)+(math.pi/2 if by<0 else -math.pi/2); B.lathe([(.20,0),(.20,.03),(.215,.035),(.2155,.25),(.2135,.42),(.215,.60),(.215,.80),(.225,.81),(.225,.86),(.21,.875),(.185,.875),(.18,.86)],(bx,by,0),m["binpaint"],32); B.lathe([(.18,.855),(.12,.862),(0,.858)],(bx,by,0),m["sand"],24); [B.lathe([(.216,z),(.2185,z+.003),(.2185,z+.012),(.216,z+.015)],(bx,by,0),m["brass"],32) for z in (.09,.74)]
        Mb=T3(bx,by,0,a); B.box((.20,.222),(-.09,.09),(.56,.70),"black",.01,Mb); v=[];uv=[];
        for k in range(7):
            t=k/6; an=(t-.5)*.8; v+=[Mb@Vector((.2175*math.cos(an),.2175*math.sin(an),.22)),Mb@Vector((.2175*math.cos(an),.2175*math.sin(an),.40))]
        U=lambda t,h:((0+t)/4,0+.10+h*.32); B.add(v,[(2*k,2*k+2,2*k+3,2*k+1) for k in range(6)],"signs",uv=[[U(k/6,0),U((k+1)/6,0),U((k+1)/6,1),U(k/6,1)] for k in range(6)],smooth=True)
        for _ in range(R.randrange(3,8)): q=R.random()*6; rr=R.uniform(.02,.14); p=Vector((bx+rr*math.cos(q),by+rr*math.sin(q),.862)); B.tube([p,p+Vector((R.gauss(0,.008),R.gauss(0,.008),R.uniform(.012,.028)))],.004,"filter",6)
    B.obj("SHELL_furniture",Z["COURT"]); G.obj("SHELL_furniture_glass",Z["COURT"])
def cell(c): i,j=c%4,c//4; return [(i/4,1-(j+1)/2),((i+1)/4,1-(j+1)/2),((i+1)/4,1-j/2),(i/4,1-j/2)]
def plate(B,Mx,w,h,c,back="alu",t=.012):
    """sign plate on local +X face"""
    B.box((0,t),(-w/2-.01,w/2+.01),(-h/2-.01,h/2+.01),back,.002,Mx); B.add([Mx@Vector(p) for p in ((t+.001,-w/2,-h/2),(t+.001,w/2,-h/2),(t+.001,w/2,h/2),(t+.001,-w/2,h/2))],[(0,1,2,3)],"signs",uv=[cell(c)])
def door(B,Mx,w=.95,h=2.1,mat="whitemetal",leaf="teal_lo",ajar=0.0,window=False,sg=1):
    """steel door on local +X face, frame + leaf, hinge at -y*sg"""
    for a,b,c,d in ((-w/2-.06,-w/2,0,h+.06),(w/2,w/2+.06,0,h+.06),(-w/2,w/2,h,h+.06)): B.box((-.02,.035),(a,b),(c,d),mat,.004,Mx)
    L=Mx@Matrix.Translation((.0,-sg*w/2,0))@Matrix.Rotation(-sg*ajar,4,'Z'); B.box((-.022,.022),(min(0.005,sg*(w-.005)),max(0.005,sg*(w-.005))),(.012,h-.004),leaf,.002,L); B.box((.022,.024),(min(sg*.04,sg*(w-.04)),max(sg*.04,sg*(w-.04))),(.03,.30),"alu",.0008,L)
    B.tube([L@Vector((.022,sg*(w-.09),1.02)),L@Vector((.065,sg*(w-.09),1.02)),L@Vector((.065,sg*(w-.21),1.02))],.009,"alu",8); B.lathe([(.027,0),(.027,.006),(0,.008)],(0,0,0),m["alu"],16,M=L@Matrix.Translation((.022,sg*(w-.09),1.02))@Matrix.Rotation(math.pi/2,4,'Y'))
    if window: B.box((.0225,.026),(min(sg*.55,sg*.80),max(sg*.55,sg*.80)),(1.35,1.85),"black",.002,L)
def backwall(Z):
    """x 41.5 below the food court: tile, painted sun, doors, vending machines, the escalators' underside"""
    B,TI=MX(),MX(); X=XE; F=lambda y,z,yaw=math.pi: Matrix.Translation((X,y,z))@Matrix.Rotation(yaw,4,'Z'); acc=lambda i,j,k,mm: "tile_t" if j in (6,13) else "tile_r" if j==14 else None
    for a,b in ((-6,-5.06),(-2.94,6)): tiles(TI,(X,a),(X,b),.12,2.33,.15,accent=acc,dmg=.05,side=1); B.box((X-.022,X),(a,b),(0,.118),"stone",.005)
    B.box((X-.03,X),(-5,-3),(2.3,2.36),"whitemetal",.004)
    for y,sg in ((-4.5,-1),(-3.5,1)): door(B,F(y,0)@Matrix.Translation((-.10,0,0)),.98,2.28,sg=sg*-1,window=True)
    plate(B,F(-3.5,1.55)@Matrix.Translation((-.07,0,0)),.26,.26,5)
    # sun over seven rays, in relief, faded: the 1991 refit
    c=Vector((X-.012,2.9,2.62)); r=1.05; n=24; B.add([c]+[c+Vector((0,.52*math.cos(math.pi*i/n),.52*math.sin(math.pi*i/n))) for i in range(n+1)],[(0,i+2,i+1) for i in range(n)],"terra")
    for i in range(7): a=math.pi*(i+.5)/7; w=.085; B.add([c+Vector((-.004,q*math.cos(b),q*math.sin(b))) for q,b in ((.64,a-w),(1.02,a-w*.6),(1.02,a+w*.6),(.64,a+w))],[(3,2,1,0)],"terra" if i%2 else "mauve")
    for z0,z1,mt in ((2.36,2.46,"turq"),(2.50,2.54,"mauve")): B.box((X-.012,X),(-6,6),(z0,z1),mt,.002)
    # vending machines, dead
    for y,mt,cl in ((4.75,"mauve",(4,)),(3.75,"turq",(4,))):
        Mx=Matrix.Translation((X-.42+R.gauss(0,.02),y,0))@Matrix.Rotation(math.pi+R.gauss(0,.03),4,'Z'); B.box((-.38,.38),(-.44,.44),(.06,1.85),"black",.012,Mx); B.box((.38,.396),(-.43,.43),(.08,1.84),"black",.008,Mx); B.add([Mx@Vector(p) for p in ((.398,-.415,.42),(.398,.415,.42),(.398,.415,1.82),(.398,-.415,1.82))],[(0,1,2,3)],"vend1" if y>4 else "vend2",uv=[[(0,0),(1,0),(1,1),(0,1)]]); B.box((.392,.43),(-.34,.02),(.16,.36),"dark",.012,Mx); [B.box((.398,.412),(.255,.375),(.92+k*.062,.965+k*.062),"whitemetal",.004,Mx) for k in range(9)]; B.box((.398,.408),(.26,.37),(.62,.80),"alu",.004,Mx); B.box((.40,.418),(.29,.34),(.70,.73),"dark",.002,Mx); B.tube([Mx@Vector((.38,.43,.3)),Mx@Vector((.42,.425,.3)),Mx@Vector((.42,.425,1.7)),Mx@Vector((.38,.43,1.7))],.006,"alu",6)
    hose(B,F(1.95,1.35)); plate(B,F(-2.4,1.62),.34,.34,3,"black",.004)
    # soffit of the escalator truss: folded teal panels down to the pit
    a=math.radians(30);
    for i in range(6):
        t0,t1=i/6,(i+1)/6; x0,x1=32.35+(39.75-32.35)*t0,32.35+(39.75-32.35)*t1; z0,z1=(x0-30.5)*math.tan(a)-1.06,(x1-30.5)*math.tan(a)-1.06; z1=min(z1,4.19); B.beam((x0+.004,0,z0),(x1-.004,0,z1),3.24,.03,"teal_lo",ch=.004)
        for y in (-1.45,-.5,.5,1.45): B.lathe([(0,-.003),(.007,-.002),(.008,0)],(0,0,0),m["alu"],8,M=Matrix.Translation(((x0+x1)/2-.5,y,(z0+z1)/2-.5*math.tan(a)-.016)))
    for y in (-1.4,1.4): B.box((37.9,38.1),(y-.1,y+.1),(0,3.3),"teal_lo",.01)
    B.obj("SHELL_backwall",Z["ESC"]); TI.obj("SHELL_backwall_tiles",Z["ESC"])
def hose(B,Mx):
    B.box((-.02,.03),(-.40,.40),(-.45,.45),"whitemetal",.004,Mx); B.box((.028,.034),(-.35,.35),(-.40,.40),"redpipe",.003,Mx); B.box((.034,.037),(-.28,.28),(-.05,.33),"dark",.002,Mx); plate(B,Mx@Matrix.Translation((.034,0,-.22)),.26,.26,2,"alu",.002)
    for i in range(7): B.tube([Mx@Vector((.045,-.24+i*.08,.30)),Mx@Vector((.05,-.24+i*.08,.0)),Mx@Vector((.045,-.20+i*.08,-.03))],.017,"hosec",6)
def corridors(Z):
    B=MX()
    for s in (-1,1):
        x0,x1=NICHE_X[0]+1.25,NICHE_X[0]+2.35; y0,y1=s*(UY+.2),s*(UY+6.0); xa,xb=x0-.2,x1+.5
        B.box((xa,xb),(y0,y1),(-.05,-.003),"vinyl"); B.quad([(xa,y0,0),(xa,y1,0),(xa,y1,2.7),(xa,y0,2.7)],"cream_lo"); B.quad([(xb,y0,0),(xb,y1,0),(xb,y1,2.7),(xb,y0,2.7)],"cream_lo"); B.quad([(xa,y1,0),(xb,y1,0),(xb,y1,2.7),(xa,y1,2.7)],"cream_lo"); B.quad([(xa,y0,2.6),(xb,y0,2.6),(xb,y1,2.6),(xa,y1,2.6)],"gyp"); B.quad([(xa,y0,2.3),(xb,y0,2.3),(xb,y0,2.7),(xa,y0,2.7)],"cream_lo")
        for a,b in ((x0-.05,x0),(x1,x1+.05)): B.box((a,b),(s*(UY-.02),s*(UY+.22)),(0,2.34),"teal_lo",.004)
        B.box((x0-.05,x1+.05),(s*(UY-.02),s*(UY+.22)),(2.29,2.34),"teal_lo",.004); face=lambda x,z: Matrix.Translation((x,s*UY,z))@Matrix.Rotation(-s*math.pi/2,4,'Z')
        door(B,Matrix.Translation(((x0+x1)/2,y1-s*.03,0))@Matrix.Rotation(-s*math.pi/2,4,'Z'),window=True)
        if s<0:                                                   # restrooms side: sign, two payphones, one receiver hanging
            plate(B,face((x0+x1)/2,2.62),.85,.45,1)
            for i,x in enumerate((7.02,7.55)): phone(B,face(x,1.25),i==1)
        else:
            door(B,Matrix.Translation(((x0+x1)/2,s*(UY+.06),0))@Matrix.Rotation(-s*math.pi/2,4,'Z'),w=1.04,h=2.28,ajar=.62); plate(B,face((x0+x1)/2,2.62),.4,.4,5); hose(B,face(7.35,1.30))
    B.obj("SHELL_corridors",Z["COURT"])
def phone(B,Mx,hang):
    B.box((0,.42),(-.23,.23),(-.34,-.30),"alu",.004,Mx); [B.box((0,.36),(s*.235-.012,s*.235+.012),(-.36,.55),"smokedpanel",.01,Mx) for s in (-1,1)]; B.box((0,.36),(-.245,.245),(.53,.56),"teal_lo",.006,Mx); B.box((0,.13),(-.15,.15),(-.28,.28),"black",.012,Mx); B.box((.13,.137),(-.135,.135),(-.265,.265),"alu",.003,Mx); B.box((.137,.145),(.0,.115),(-.02,.12),"black",.002,Mx)
    for r in range(4):
        for c in range(3): B.box((.145,.150),(.012+c*.036,.038+c*.036),(-.012+r*.033,.010+r*.033),"nickel",.003,Mx)
    B.box((.137,.150),(-.02,.11),(-.22,-.13),"dark",.004,Mx); plate(B,Mx@Matrix.Translation((.137,.055,.20)),.10,.07,3,"alu",.001); B.box((.13,.19),(-.115,-.055),(.10,.16),"alu",.006,Mx); B.box((.13,.19),(-.115,-.055),(-.10,-.05),"alu",.006,Mx)
    W=lambda *p: Mx@Vector(p);
    if hang:
        pts=[W(.10,-.13,-.24)]+[W(.12+.02*math.sin(k),-.16-.01*k*.3,-.30-k*.055) for k in range(9)]; B.tube(pts,.0055,"alu",6); e=pts[-1]; B.tube([e,e-Vector((0,0,.02)),e-Vector((0,0,.21))],[.012,.013,.013],"black",10); [B.lathe([(.012,-.012),(.028,-.006),(.028,.010),(.010,.014)],tuple(e-Vector((0,0,q))),m["black"],14) for q in (.03,.20)]
    else: B.tube([W(.175,-.085,.17),W(.21,-.085,.06),W(.175,-.085,-.09)],.015,"black",10); B.tube([W(.175,-.085,-.09),W(.16,-.12,-.35),W(.14,-.05,-.42),W(.10,.0,-.27)],.0055,"alu",6)
def technical(Z):
    B=MX(); S=ct.load("events.json");
    for (x,y,z) in S.get("speakers",[]):
        if x>41: continue
        z=SF if z<5 else CE
        if inside(VOID,x,y) and z==SF: continue
        if inside(offset_poly(SKY,-.1),x,y) and z==CE: continue
        B.lathe([(.125,0),(.122,-.008),(.108,-.012),(.10,-.006)],(x,y,z-.001),m["whitemetal"],28); [B.lathe([(r+.004,-.008),(r+.004,-.0095),(r-.002,-.0095)],(x,y,z),m["whitemetal"],24) for r in (.02,.035,.05,.065,.08,.095)]; B.lathe([(.10,-.004),(0,-.004)],(x,y,z),m["dark"],20)
    for x in np.arange(6.3,41,3.1):
        for s in (-1,1):
            for y in (4.32,5.62): B.lathe([(.034,0),(.030,-.006),(.012,-.010),(.010,-.030),(.024,-.032),(.024,-.035),(0,-.035)],(x,s*y,SF),m["brass"],12)
    for i,x in enumerate((9.0,15.2,21.0,27.0,34.2)):
        s=1 if i%2 else -1; B.lathe([(.055,0),(.055,-.02),(.045,-.045),(.02,-.05),(0,-.05)],(x,s*4.35,SF),m["whitemetal"],24); B.box((x+.8,x+1.35),(s*5.2-.275,s*5.2+.275),(SF-.006,SF+.02),"whitemetal",.004); [B.beam((x+.82+k*.055,s*5.2-.25,SF-.004),(x+.82+k*.055,s*5.2+.25,SF-.004),.03,.003,"alu") for k in range(10)]
    x,y,z=ct.SECURITY_CAM; B.box((x-.05,x+.05),(y-.05,y+.05),(SF-.02,SF+.01),"alu",.004); B.tube([(x,y,SF),(x,y,z+.07)],.014,"alu",8)
    def face(x,s,z): return Matrix.Translation((x,s*(SY-.013),z))@Matrix.Rotation(-s*math.pi/2,4,'Z')
    plate(B,face(11.7,1,1.62),.30,.30,0,"brass",.006)                                   # walkers' quarter mile
    for x,s,z,k in ((15.55,-1,1.45,"alarm"),(24.65,-1,1.45,"alarm"),(19.2,1,1.45,"alarm"),(8.45,-1,.42,"outlet"),(11.72,1,.42,"outlet"),(21.8,1,.42,"outlet"),(18.2,-1,.42,"outlet"),(8.3,1,1.5,"thermo"),(29.8,-1,1.5,"thermo")):
        Mx=face(x,s,z)
        if k=="alarm": B.box((0,.045),(-.06,.06),(-.08,.08),"redpipe",.006,Mx); B.box((.045,.052),(-.045,.045),(-.035,-.01),"whitemetal",.003,Mx); B.box((0,.05),(-.07,.07),(.62,.80),"redpipe",.006,Mx); B.box((.05,.075),(-.03,.03),(.65,.70),"nickel",.004,Mx)
        elif k=="outlet": B.box((0,.006),(-.036,.036),(-.058,.058),"whitemetal",.002,Mx); [B.box((.006,.0075),(-.017,.017),(q-.014,q+.014),"gyp",.001,Mx) for q in (-.025,.025)]
        else: B.box((0,.028),(-.045,.045),(-.06,.06),"kraft",.006,Mx); B.box((.028,.031),(-.03,.03),(.0,.03),"dark",.001,Mx)
    # surface conduit up the back piers and along the soffit edge, cable tray above the back wall
    for x,s in ((29.6,1),(31.0,-1),(37.2,1)): B.tube([(x,s*(SY-.03),.4),(x,s*(SY-.03),SF)],.011,"galv",6); B.box((x-.04,x+.04),(s*(SY-.055),s*SY),(.32,.44),"galv",.004); [B.box((x-.02,x+.02),(s*(SY-.045),s*(SY-.012)),(q,q+.015),"galv") for q in (1.1,2.2,3.3)]
    # pale places where things hung for thirteen years
    for x,s,z,w,h in ((30.3,1,3.35,1.2,.62),(37.0,-1,2.95,.9,.6)): B.box((x-w/2,x+w/2),(s*(SY-.0015),s*SY),(z-h/2,z+h/2),"cream_lo",.0005)
    for x,s,z,w,h in ((34.5,1,8.15,.8,.5),(7.0,-1,8.2,1.6,.5),(6.6,1,8.2,1.5,.45),(14.75,1,6.6,.4,.55),(21.75,-1,6.3,.42,.6),(28.25,1,6.4,.42,.6)): B.box((x-w/2,x+w/2),(s*(UY-.0015),s*UY),(z-h/2,z+h/2),"palepatch",.0005); [B.tube([(x+q*w*.42,s*UY,z+h*.4),(x+q*w*.42,s*(UY-.02),z+h*.4)],.004,"alu",5) for q in (-1,1)]
    B.obj("SHELL_technical",Z["CONC"])
def ghost(col,text,x0,y,z,h,s,font="GOTHICB.TTF",keep=(),name="g"):
    """letters that hung here for thirteen years: clean paint in their shape, fixing holes, now and then one letter still up"""
    f=bpy.data.fonts.load(r"{{FONTS}}/"+font,check_existing=True); x=0
    for i,ch in enumerate(text):
        if ch==" ": x+=h*.45; continue
        cu=bpy.data.curves.new("SHELL_g","FONT"); cu.body=ch; cu.font=f; cu.size=h*1.38; cu.resolution_u=3; up=i in keep
        if up: cu.extrude=.03; cu.bevel_depth=.004
        o=bpy.data.objects.new("tmp",cu); col.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); mn=min(v.co.x for v in me.vertices); mx=max(v.co.x for v in me.vertices)
        for v in me.vertices: v.co.x-=mn
        me.materials.clear(); me.materials.append(m["terra"] if up else m["palepatch"]); n=bpy.data.objects.new(f"SHELL_{name}_{i}",me); col.objects.link(n); d=-s; n.matrix_world=Matrix.Translation((x0-d*x,y-s*(.034 if up else .0012),z))@Matrix.Rotation(math.pi if s<0 else 0,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')@(Matrix.Rotation(-.12,4,'Z') if up else Matrix.Identity(4)); x+=mx-mn+h*.16
    return x
def landing(Z):
    """upper level beside the escalator head: the camera passes this at f845 to f878"""
    B,G=MX(),MX()
    face=lambda x,s,z: Matrix.Translation((x,s*UY,z))@Matrix.Rotation(-s*math.pi/2,4,'Z')
    ghost(Z["ESC"],"SHOE REPAIR",31.65,SY-.0585,3.36,.46,1,keep=(6,),name="ghostC"); ghost(Z["ESC"],"KEYS CUT",35.22,SY-.0585,3.36,.19,1,name="ghostD")      # over the shutter behind the photo booth, close to the camera f650 to f715
    ghost(Z["UPPER"],"SUNDAY BEST",35.15,UY,7.95,.34,1,keep=(2,),name="ghostA"); ghost(Z["UPPER"],"PIANOS",38.1,-UY,7.95,.36,-1,"georgiab.ttf",keep=(5,),name="ghostB")
    for s in (-1,1):
        tiles(B,(38.28,s*UY),(41.42,s*UY),Z1+.14,Z1+1.19,.15,accent=lambda i,j,k,mm: "tile_t" if j==6 else "tile_r" if j==5 else None,dmg=.10,side=-s)
        for k in range(3): x=38.6+k*1.05; [B.lathe([(0,.0012),(.004,.001),(.005,0)],(0,0,0),m["alu"],6,M=face(x+q,s,7.3)@Matrix.Rotation(math.pi/2,4,'Y')) for q in (0,.4)]
    # four payphones, one receiver torn down, the FOOD COURT box above them, directory in a wall case
    for i,x in enumerate((38.62,39.14,39.66,40.18)): phone(B,face(x,1,Z1+1.27),i==2)
    # phone books in black binders under the shelves, notes and stickers
    nc=lambda c:[((c%2)*.5,1-(c//2+1)*.5),((c%2+1)*.5,1-(c//2+1)*.5),((c%2+1)*.5,1-(c//2)*.5),((c%2)*.5,1-(c//2)*.5)]
    def note(x,z,w,h,c,rot=0.0,off=.004):
        Mn=face(x,1,z)@Matrix.Rotation(rot,4,'X'); n=5; v=[];uv=[]; u4=nc(c)
        for i in range(n+1):
            t=i/n; cur=.018*t**3; v+=[Mn@Vector((off+cur*.4,-w/2,h/2-h*t)),Mn@Vector((off+cur,w/2,h/2-h*t))]
        q=lambda s_,t:(u4[0][0]+(u4[1][0]-u4[0][0])*s_,u4[2][1]+(u4[0][1]-u4[2][1])*t); B.add(v,[(2*k,2*k+2,2*k+3,2*k+1) for k in range(n)],"notes",uv=[[q(0,k/n),q(0,(k+1)/n),q(1,(k+1)/n),q(1,k/n)] for k in range(n)],smooth=True)
    for x,op in ((38.62,0),(39.66,1)):
        Mb=face(x,1,Z1+.79)@Matrix.Rotation(.10+.05*op,4,'Y'); B.box((.10,.16),(-.12,.12),(-.17,.13),"black",.006,Mb); B.box((.108,.152),(-.115,.113),(-.178,-.165),"kraft",.002,Mb); B.tube([Mb@Vector((.13,0,.13)),Mb@Vector((.12,.02,.17)),face(x,1,Z1+.98)@Vector((.12,0,0))],.004,"alu",6)
    B.box((39.14-.10,39.14+.09),(UY-.19,UY-.16),(Z1+.42,Z1+.44),"kraft",.002)
    note(39.66,Z1+1.50,.15,.15,0,.07,.150); [note(x,Z1+1.42,.085,.085,1,0,.1385) for x in (38.62,39.14,40.18)]; note(40.34,Z1+1.42,.10,.10,2,-.05,.004); note(38.36,Z1+1.62,.21,.28,3,.03,.004)
    B.beam((38.34,UY-.012,Z1+.98),(40.46,UY-.012,Z1+.98),.03,.02,"brass")
    x0,x1,z0,z1=38.45,40.45,Z1+2.36,Z1+2.92; B.box((x0-.03,x1+.03),(UY-.17,UY),(z0-.03,z1+.03),"teal",.012); [B.box((a,b),(UY-.182,UY-.168),(c,d),"alu",.003) for a,b,c,d in ((x0-.035,x1+.035,z0-.035,z0),(x0-.035,x1+.035,z1,z1+.035),(x0-.035,x0,z0,z1),(x1,x1+.035,z0,z1))]
    T=MX(); T.add([(-1.0,0,-.28),(1.0,0,-.28),(1.0,0,.28),(-1.0,0,.28)],[(0,1,2,3)],"arrow",uv=[[(0,0),(1,0),(1,1),(0,1)]]); ob=T.obj("SHELL_FOODCOURT_ARROW",Z["UPPER"]); ob.location=((x0+x1)/2,UY-.176,(z0+z1)/2); ob.data.uv_layers.active=ob.data.uv_layers["uv"]; ob.data.uv_layers["uv"].active_render=True; ct.tag_lamp(ob,"F1","sign",.8); ob["ct_rgb"]=(1.0,.74,.42); ob["ct_fate"]="early"
    B.tube([(38.9,UY-.02,z1+.03),(38.9,UY-.02,CE)],.011,"galv",6)
    # TELEPHONES light box with a bare tube under it: the only light on this wall until F1 comes (f875)
    p0,p1,q0,q1=38.42,40.38,Z1+1.96,Z1+2.17; B.box((p0-.02,p1+.02),(UY-.20,UY),(q0-.02,q1+.02),"alu",.006); T=MX(); T.add([(-.98,0,-.105),(.98,0,-.105),(.98,0,.105),(-.98,0,.105)],[(0,1,2,3)],"phones",uv=[[(0,0),(1,0),(1,1),(0,1)]]); ob=T.obj("SHELL_PHONES_SIGN",Z["UPPER"]); ob.location=((p0+p1)/2,UY-.203,(q0+q1)/2); ob.data.uv_layers.active=ob.data.uv_layers["uv"]; ob.data.uv_layers["uv"].active_render=True; ct.tag_lamp(ob,"ESC","sign",.30); ob["ct_rgb"]=(.45,.70,1.0); ob["ct_lamp"]=0
    from zone_b import tubeobj
    tb=tubeobj("PHONES_TUBE",(p0+p1)/2,UY-.10,q0-.045,1.18,"X","ESC",Z["UPPER"],n=1); tb["ct_power"]=.30; tb["ct_rgb"]=(.80,.93,1.0); [B.box(((p0+p1)/2+s_*.60-.012,(p0+p1)/2+s_*.60+.012),(UY-.125,UY-.075),(q0-.07,q0-.02),"whitemetal",.003) for s_ in (-1,1)]
    Mx=face(41.0,1,Z1+2.20); B.box((0,.05),(-.40,.40),(-.74,.74),"brass",.006,Mx); B.add([Mx@Vector(p) for p in ((.0515,-.36,-.70),(.0515,.36,-.70),(.0515,.36,.70),(.0515,-.36,.70))],[(0,1,2,3)],"directory",uv=[[(0,0),(1,0),(1,1),(0,1)]]); G.add([Mx@Vector(p) for p in ((.06,-.36,-.70),(.06,.36,-.70),(.06,.36,.70),(.06,-.36,.70))],[(0,1,2,3)],"shopglass"); [B.box((.05,.066),(a,b),(c,d),"brass",.002,Mx) for a,b,c,d in ((-.40,-.36,-.74,.74),(.36,.40,-.74,.74),(-.36,.36,-.74,-.70),(-.36,.36,.70,.74))]
    hose(B,face(39.0,-1,Z1+1.62)); plate(B,face(40.2,-1,Z1+1.75),.50,.50,1,"alu",.006); plate(B,face(39.75,-1,Z1+1.72),.26,.26,3,"kraft",.002)
    # drinking fountain
    Mx=face(40.55,-1,Z1); B.box((0,.34),(-.22,.22),(.50,.86),"nickel",.02,Mx); B.box((.02,.32),(-.20,.20),(.855,.865),"alu",.003,Mx); B.tube([Mx@Vector((.08,.12,.86)),Mx@Vector((.08,.12,.93)),Mx@Vector((.12,.10,.95))],.010,"nickel",8)
    # gumball machine on its stand: colours gone on the side that faces the light
    c=(37.13,6.62,Z1); B.lathe([(.17,0),(.17,.02),(.05,.05),(.032,.08),(.032,.62),(.10,.66),(.13,.68)],c,m["teal"],24); B.box((c[0]-.12,c[0]+.12),(c[1]-.12,c[1]+.12),(Z1+.68,Z1+.92),"redpipe",.015); B.lathe([(.10,.92),(.115,.93),(.115,.95)],c,m["alu"],24); B.lathe([(.12,1.20),(.12,1.215),(.09,1.26),(.03,1.285),(0,1.29)],c,m["redpipe"],24)
    G.lathe([(.09,.95),(.135,1.0),(.145,1.075),(.135,1.15),(.10,1.20)],c,m["shopglass"],24); B.box((c[0]-.03,c[0]+.03),(c[1]-.145,c[1]-.12),(Z1+.72,Z1+.78),"alu",.004); B.lathe([(.03,0),(.03,.012),(0,.014)],(0,0,0),m["alu"],16,M=Matrix.Translation((c[0],c[1]-.12,Z1+.85))@Matrix.Rotation(math.pi/2,4,'X'))
    n=0
    while n<260:
        x,y,z=R.uniform(-.13,.13),R.uniform(-.13,.13),R.uniform(.96,1.12); r=math.sqrt(x*x+y*y+((z-1.075)*1.1)**2)
        if r>.128 or r<.085: continue
        n+=1; B.lathe([(0,-.011),(.0085,-.0065),(.011,0),(.0085,.0065),(0,.011)],(c[0]+x,c[1]+y,Z1+z),m["gum"],7)
    B.obj("SHELL_landing",Z["UPPER"]); G.obj("SHELL_landing_glass",Z["UPPER"])
STEPS=[("landing",landing),("fountain",fountain),("planters",planters),("columns",columns),("furniture",furniture),("backwall",backwall),("corridors",corridors),("technical",technical)]

import sys; sys.path.insert(0, r"{{FOLDER}}/seats/SHELL")
from geo import *; from geo import _a,_h,_v,_vh
ct.reset(); random.seed(4)
TOP=ct.coll("GREY"); Z={k:ct.coll("GREY."+k,TOP) for k in ("COURT","CONC","UPPER","ESC","FOOD","WEST","OUT")}
sm=simple_mat
floor=sm("GREY_floor",(.72,.67,.6),.28); wall=sm("GREY_wall",(.78,.64,.54),.7); ceil=sm("GREY_ceil",(.7,.68,.63),.9); steel=sm("GREY_teal",(.2,.4,.4),.45); brass=sm("GREY_brass",(.6,.48,.27),.35,metal=1)
store=sm("GREY_store",(.42,.38,.36),.8); glass=sm("GREY_smoked",(.1,.1,.1),.1); plant=sm("GREY_plant",(.25,.3,.15),.8); table=sm("GREY_table",(.55,.5,.45),.5); dark=sm("GREY_dark",(.12,.12,.13),.8)
tube=sm("GREY_tube",(.95,1,.92),.5,emit=12); warm=sm("GREY_warm",(1,.72,.42),.5,emit=40); red=sm("GREY_red",(1,.08,.05),.5,emit=6); sign=sm("GREY_sign",(.9,.4,.8),.5,emit=4)
Z0,Z1,SF,CE=ct.Z0,ct.Z1,ct.SOFFIT,ct.CEIL
# --- floors
b=MB(); b.poly(GROUND,Z0,floor); b.obj("GREY_floor_ground",Z["CONC"])
b=MB(); b.poly(UPPER,Z1,floor,[VOID]); b.poly(UPPER,SF,ceil,[VOID],up=False); b.ribbon(VOID,SF,Z1,wall,flip=True); b.obj("GREY_upper_slab",Z["UPPER"])
# railings: posts + smoked glass + handrail along the void edge
b=MB(); n=len(VOID)
for i in range(n):
    p,q=VOID[i],VOID[(i+1)%n]
    if p[0]==q[0]==ct.LANDING_X[0]:   # landing side: leave the escalators free
        segs=[((p[0],s*VY),(p[0],s*1.65)) for s in (-1,1)]
    else: segs=[(p,q)]
    for a,c in segs:
        b.beam((*a,Z1+1.05),(*c,Z1+1.05),.07,.06,brass); b.beam((*a,Z1+.55),(*c,Z1+.55),.012,.8,glass)
b.obj("GREY_railing",Z["UPPER"])
# --- ground walls and stores
b=MB(); st=MB()
for s in (-1,1):
    ops=[(x0-NICHE_X[1],x1-NICHE_X[1],0,OPEN_H) for k,(nm,sd,x0,x1) in ct.STORES.items() if sd==s]
    b.wall((NICHE_X[1],s*SY),(XE,s*SY),0,SF,.2,wall,ops,side=s)
    b.wall((NICHE_X[1],s*UY),(NICHE_X[1],s*SY),0,SF,.2,wall,side=s)
    b.wall((NICHE_X[0],s*UY),(NICHE_X[1],s*UY),0,SF,.2,wall,side=s)
    b.wall((CX+_h,s*_a),(NICHE_X[0],s*UY),0,SF,.2,wall,side=s)
    b.wall((CX-_h,s*_a),(CX+_h,s*_a),0,SF,.2,wall,side=s)
    b.wall((CX-_a,s*WEST_Y),(CX-_h,s*_a),0,SF,.2,wall,side=s)
    b.wall((ct.ANCHOR_X,s*WEST_Y),(CX-_a,s*WEST_Y),0,CE,.2,wall,side=s)
    # upper walls
    uo=[(x0-NICHE_X[0],x1-NICHE_X[0],Z1,UP_OPEN[1]) for k,(nm,sd,x0,x1) in ct.UPPER_STORES.items() if sd==s]
    b.wall((NICHE_X[0],s*UY),(XE,s*UY),Z1,CE,.2,wall,uo,side=s)
    for p,q in (((CX+_h,s*_a),(NICHE_X[0],s*UY)),((CX-_h,s*_a),(CX+_h,s*_a)),((CX-_a,s*WEST_Y),(CX-_h,s*_a))): b.wall(p,q,Z1,CE,.2,wall,side=s)
b.wall((XE,-SY),(XE,SY),0,SF,.2,wall,side=-1)
b.obj("GREY_walls",Z["CONC"])
for k,(nm,s,x0,x1) in list(ct.STORES.items())+list(ct.UPPER_STORES.items()):
    up=k in ct.UPPER_STORES; y0=(UY if up else SY); zf=Z1 if up else 0; r=MB(); d=y0+ct.STORE_DEPTH; zt=zf+3.4
    r.box((x0-.1,x1+.1),(s*(y0+.0),s*d),(zf-.05,zf-.001),floor); r.box((x0-.1,x1+.1),(s*(y0+.2),s*d),(zt,zt+.05),ceil); r.box((x0-.1,x1+.1),(s*d,s*(d+.1)),(zf,zt),store)
    for x in (x0-.1,x1+.05): r.box((x,x+.05),(s*(y0+.2),s*d),(zf,zt),store)
    if not up: r.box((x0+.5,x1-.5),(s*(y0-.1),s*(y0-.02)),(3.1,3.8),sign)
    ob=r.obj("GREY_store_"+k,Z["UPPER" if up else "CONC"])
    if not up: ct.tag_lamp(ob,ct.bank_at((x0+x1)/2),"sign",40)
# --- ceilings, skylight
b=MB(); b.poly(CEILING,CE,ceil,[SKY],up=False); b.ribbon(SKY,CE,ct.SKY_BASE_Z,wall,flip=True); b.obj("GREY_ceiling",Z["UPPER"])
b=MB(); A=(CX,0,ct.SKY_APEX_Z)
for i in range(8):
    p,q=SKY[i],SKY[(i+1)%8]; P,Q=Vector((*p,ct.SKY_BASE_Z)),Vector((*q,ct.SKY_BASE_Z)); a=Vector(A); b.beam(P,a,.09,.14,steel); b.beam(P,Q,.1,.16,steel)
    for u in (.33,.66): b.beam(P.lerp(a,u),Q.lerp(a,u),.05,.07,steel)
    for u in (.33,.66): b.beam(P.lerp(Q,u),P.lerp(Q,u).lerp(a,1-.0) if False else P.lerp(a,.66).lerp(Q.lerp(a,.66),u),.04,.06,steel)
b.obj("GREY_skylight",Z["COURT"])
# --- court furniture
b=MB(); c=ct.CLOCK
b.lathe([(.28,0),(.28,.25),(.12,.4),(.08,.9),(.07,c[2]-ct.CLOCK_HALF)],(0,0,0),steel,16); h=ct.CLOCK_HALF
b.box((-h+.02,h-.02),(-h+.02,h-.02),(c[2]-h,c[2]+h),steel)
for ax,sg in ((0,-1),(0,1),(1,-1),(1,1)):
    R=Matrix.Translation(Vector(c))@Matrix.Rotation({(0,1):0,(1,1):math.pi/2,(0,-1):math.pi,(1,-1):-math.pi/2}[(ax,sg)],4,'Z')@Matrix.Rotation(math.pi/2,4,'Y')
    b.lathe([(0,h-.018),(ct.DIAL_R,h-.018),(ct.DIAL_R,h+.03),(.41,h+.03),(.41,h-.05)],(0,0,0),floor,40,M=R)
b.obj("GREY_clock",Z["COURT"])
b=MB(); F=ct.FOUNTAIN; R=ct.FOUNTAIN_R; b.lathe([(R,0),(R,.45),(R-.3,.45),(R-.3,.15),(.6,.15),(.6,.7),(.25,.75),(.25,1.1),(0,1.1)],(*F,0),wall,32); b.obj("GREY_fountain",Z["COURT"])
b=MB(); T=ct.TREE; r=ct.TREE_PLANTER_R; b.lathe([(r,0),(r,.55),(r-.12,.55),(r-.12,.45),(0,.45)],(*T,0),wall,8,smooth=False)
b.tube([(*T,.4),(T[0]+.1,T[1]+.2,2.5),(T[0]-.4,T[1]+.9,4.2),(T[0]-.7,T[1]+1.4,6.2)],[.08,.06,.045,.02],plant)
for i in range(9): b.lathe([(0,-.4),(.55,0),(0,.4)],(T[0]-.5+random.uniform(-.9,.9),T[1]+1+random.uniform(-.9,.9),random.uniform(3.8,6.2)),plant,8)
for x,y in ct.PALMS:
    b.lathe([(.55,0),(.7,.6),(.6,.6),(.6,.5),(0,.5)],(x,y,0),wall,16); b.tube([(x,y,.4),(x+.05,y,1.8),(x+.12,y,3.0)],.07,plant)
    for i in range(8): a=i*.785; b.beam((x+.12,y,3.0),(x+.12+.8*math.cos(a),y+.8*math.sin(a),2.2+.2*(i%3)),.12,.02,plant)
b.obj("GREY_plants",Z["COURT"])
b=MB(); x,y=ct.DIRECTORY; b.box((x-.12,x+.12),(y-.6,y+.6),(0,2.2),steel)
for x,y,yaw in ct.BENCHES:
    M=Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(yaw),4,'Z'); b.box((-.9,.9),(-.25,.25),(.38,.46),brass,M=M)
    for sx in (-.7,.7): b.box((sx-.05,sx+.05),(-.2,.2),(0,.38),steel,M=M)
b.obj("GREY_furniture",Z["COURT"])
# rocket ride, security cam
b=MB(); x,y=ct.ROCKET; b.box((x-.8,x+.8),(y-.4,y+.4),(0,.35),steel); b.beam((x-.8,y,.95),(x+.8,y,1.15),.5,.5,brass); x,y,z=ct.SECURITY_CAM; b.box((x-.12,x+.12),(y-.05,y+.05),(z-.06,z+.06),dark); b.obj("GREY_small",Z["CONC"])
# --- escalators
b=MB()
for yc in (ct.ESC_Y_UP,ct.ESC_Y_DOWN):
    x0,x1=ct.ESC_X0,ct.ESC_X1; a0,a1=x0+ct.ESC_FLAT,x0+ct.ESC_FLAT+Z1/math.tan(math.radians(30)); w=ct.ESC_STEP_W/2; n=int(round(Z1/.2))
    for i in range(n+1):
        xx=a0+(a1-a0)*i/n; b.box((xx-.36,xx),(yc-w,yc+w),(Z1*i/n-.18,Z1*i/n),dark)
    b.box((x0,a0),(yc-w,yc+w),(-.05,0.01),dark); b.box((a1,x1),(yc-w,yc+w),(Z1-.2,Z1+.01),dark)
    for sd in (-1,1):
        y=yc+sd*(w+.12)
        for (p,q) in (((x0-.7,y,0),(a0,y,0)),((a0,y,0),(a1,y,Z1)),((a1,y,Z1),(x1+.7,y,Z1))):
            P,Q=Vector(p),Vector(q); b.beam(P+Vector((0,0,.95)),Q+Vector((0,0,.95)),.08,.06,dark); b.beam(P+Vector((0,0,.5)),Q+Vector((0,0,.5)),.02,.85,glass,up=(0,0,1)); b.beam(P-Vector((0,0,.15)),Q-Vector((0,0,.15)),.2,.4,steel)
b.obj("GREY_escalators",Z["ESC"])
# --- food court
X0,X1=ct.FOOD_X; FY=ct.FOOD_Y; r0,r1=ct.FOOD_ROOF_Z; K=3.0; BH=7.9
b=MB(); b.box((X0,X1+K),(-FY-K,FY+K),(SF,Z1),floor); b.obj("GREY_food_floor",Z["FOOD"])
b=MB()
b.wall((X0,-FY-K),(X0,FY+K),Z1,r0,.2,wall,[(FY+K-ct.FOOD_OPEN_Y,FY+K+ct.FOOD_OPEN_Y,Z1,ct.FOOD_OPEN_Z)],side=-1)
rz=lambda x:r0+(r1-r0)*(x-X0)/(X1-X0)
for s in (-1,1):
    b.box((X0,X1+K),(s*(FY+K),s*(FY+K+.2)),(Z1,BH),wall); b.add([(X0,s*FY,BH),(X1,s*FY,BH),(X1,s*FY,r1),(X0,s*FY,r0)],[(0,1,2,3)],wall); b.box((X0,X1+K),(s*FY,s*(FY+K)),(BH,BH+.05),ceil)
    b.box((X0,X1),(s*FY,s*(FY+.6)),(Z1,Z1+1.1),store)
b.box((X1+K,X1+K+.2),(-FY-K,FY+K),(Z1,BH),wall); b.add([(X1,-FY,BH),(X1,FY,BH),(X1,FY,r1),(X1,-FY,r1)],[(0,1,2,3)],wall); b.box((X1,X1+K),(-FY,FY),(BH,BH+.05),ceil); b.box((X1,X1+.6),(-FY,FY),(Z1,Z1+1.1),store)
b.obj("GREY_food_walls",Z["FOOD"])
b=MB()
for i in range(7): y=-FY+i*4; b.beam((X0,y,r0),(X1,y,r1),.1,.22,steel)
for i in range(13): x=X0+i*2; b.beam((x,-FY,rz(x)),(x,FY,rz(x)),.05,.08,steel)
b.obj("GREY_food_roof",Z["FOOD"])
b=MB(); rr=random.Random(3); n=0; A=ct.AISLE; cam=[ct.cam_rough(f)[0] for f in range(ct.f(36),1441,6)]
for i in range(8):
    for j in range(8):
        x=44.2+i*2.75+rr.uniform(-.25,.25); y=-9.8+j*2.8+rr.uniform(-.25,.25)
        if A["x"][0]-.6<x<A["x"][1]+.4 and A["y"][0]-.6<y<A["y"][1]+.6: continue
        if math.dist((x,y),ct.TABLE[:2])<1.7 or math.dist((x,y),ct.PALM)<1.4 or min(math.dist((x,y),c[:2]) for c in cam)<.8: continue
        n+=1; b.box((x-.4,x+.4),(y-.4,y+.4),(Z1+.70,Z1+.74),table); b.tube([(x,y,Z1),(x,y,Z1+.7)],.04,steel,8)
        for a in range(4):
            q=a*math.pi/2+.4; b.box((x+.2*math.cos(q)-.17,x+.2*math.cos(q)+.17),(y+.2*math.sin(q)-.17,y+.2*math.sin(q)+.17),(Z1+.76,Z1+.80),dark)
            b.beam((x+.3*math.cos(q),y+.3*math.sin(q),Z1+.8),(x+.33*math.cos(q),y+.33*math.sin(q),Z1+1.2),.02,.02,dark)
print("tables",n)
x,y,z=ct.TABLE; b.box((x-.4,x+.4),(y-.4,y+.4),(z-.04,z),table); b.tube([(x,y,Z1),(x,y,z-.04)],.04,steel,8); b.lathe([(.028,0),(.041,.09)],ct.CUP,ceil,20)
for q,d in ((0,.75),(1.7,.6),(3.4,.6),(4.9,.95)):
    cx,cy=x+d*math.cos(q),y+d*math.sin(q); b.box((cx-.2,cx+.2),(cy-.2,cy+.2),(Z1+.43,Z1+.46),dark)
b.tube([(*ct.PALM,Z1),(ct.PALM[0]+.1,ct.PALM[1],Z1+3.0)],.05,sign)
b.obj("GREY_tables",Z["FOOD"])
b=MB(); x,y,z=ct.PENDANT; b.lathe([(0,.03),(.04,0),(0,-.05)],(x,y,z),warm,12); ob=b.obj("GREY_pendant_bulb",Z["FOOD"]); ct.tag_lamp(ob,"ALWAYS","bulb",40)
b=MB(); b.lathe([(.18,-.03),(.05,.12),(.02,.14)],(x,y,z),dark,20); b.tube([(x,y,z+.1),(x,y,rz(x))],.006,dark,6); b.obj("GREY_pendant_shade",Z["FOOD"])
for i,(x,y,z) in enumerate(ct.EXIT_SIGNS):
    b=MB(); b.box((x-.03,x+.03),(y-.17,y+.17),(z-.1,z+.1),red); ob=b.obj(f"GREY_exit_{i}",Z["UPPER" if i==0 else "WEST"]); ct.tag_lamp(ob,"ALWAYS","sign",2)
b=MB(); b.box((ct.ANCHOR_X-.2,ct.ANCHOR_X),(-WEST_Y,WEST_Y),(3.0,CE),wall); b.box((ct.ANCHOR_X-3,ct.ANCHOR_X-2.8),(-WEST_Y,WEST_Y),(0,3),dark); b.box((ct.ANCHOR_X,ct.ANCHOR_X+.1),(-2.6,2.6),(6.2,7.3),store); b.obj("GREY_anchor",Z["WEST"])
# --- light bars
for k,(x,ts,te) in ct.BANKS.items():
    if k[0]=="F":
        z=rz(x)-1.6; ys=(-7,0,7)
    elif k in("COURT",): continue
    else: z=ct.BAR_Z; ys=(0,)
    for j,y in enumerate(ys):
        w=1.5 if k[0]=="F" else 3.3; b=MB(); b.box((x-.09,x+.09),(y-w,y+w),(z+.03,z+.1),steel); b.obj(f"GREY_barbody_{k}_{j}",Z["FOOD" if k[0]=="F" else "WEST" if k=="WEST" else "UPPER"])
        b=MB(); b.box((x-.05,x+.05),(y-w,y+w),(z-.01,z+.03),tube); ob=b.obj(f"GREY_bar_{k}_{j}",Z["FOOD" if k[0]=="F" else "WEST" if k=="WEST" else "UPPER"]); ct.tag_lamp(ob,k,"tube",240)
    if k[0]=="B" or k=="ESC":      # soffit and gallery troffers
        for s in (-1,1):
            for z,nm in ((SF,"soffit"),(CE,"gallery")):
                b=MB(); b.box((x-.6,x+.6),(s*4.65,s*4.95) if nm=="soffit" else (s*5.2,s*5.5),(z-.012,z-.004),tube); ob=b.obj(f"GREY_{nm}_{k}_{'L' if s>0 else 'R'}",Z["CONC" if nm=="soffit" else "UPPER"]); ct.tag_lamp(ob,k,"tube",60)
for i in range(8):     # mercury downlights round the skylight curb, in the court ring ceiling
    a=(i+.5)*math.pi/4; x,y=CX+7.4*math.cos(a),7.4*math.sin(a); b=MB(); b.lathe([(0,-.01),(.14,-.01),(.14,0)],(x,y,CE),tube,20); ob=b.obj(f"GREY_merc_{i}",Z["COURT"]); ct.tag_lamp(ob,"COURT","mercury",150)
# banners
b=MB()
for x,y in ((11.5,2.6),(19.5,-2.7),(19.5,2.7),(-6.5,0)): b.box((x-.005,x+.005),(y-.45,y+.45),(6.3,8.6),sign)
ob=b.obj("GREY_banners",Z["UPPER"]); ob["lit"]=0.0
# puddles as reflective ellipses, 1 mm proud
pud=sm("GREY_puddle",(.02,.02,.02),.02); b=MB()
for i,x,y,a,c in ct.PUDDLES:
    zf=Z1 if x>41 else 0; b.poly([(x+a*math.cos(k*math.pi/16),y+c*math.sin(k*math.pi/16)) for k in range(32)],zf+.002,pud)
b.obj("GREY_puddles",Z["CONC"])
print("OBJ",len(bpy.data.objects),"POLY",sum(len(o.data.polygons) for o in bpy.data.objects)); ct.film_camera(); ct.save("SHELL","grey.blend")

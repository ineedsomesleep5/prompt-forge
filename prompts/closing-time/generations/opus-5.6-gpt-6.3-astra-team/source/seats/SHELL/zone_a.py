"""floors, slab, ceilings, walls"""
from kit import *; from kit import _a,_h,_v,_vh
Z0,Z1,SF,CE=ct.Z0,ct.Z1,ct.SOFFIT,ct.CEIL; X41=ct.CONC_X[1]
PORTALS=[7.6,11.5,15.5,19.5,23.5,29.5,37.6]
def floors(Z):
    cr=[crack(8.2,-1.9,.3,34),crack(12.4,1.0,-.5,40,w=.003),crack(17.2,-3.9,1.2,44),crack(19.95,-.3,1.4,30),crack(23.8,3.4,-.9,36,w=.0028),crack(3.3,-2.2,2.2,30),crack(-3.6,2.2,2.6,40),crack(26.6,-1.4,.7,30),crack(14.7,3.3,-1.0,26,w=.0016),crack(20.6,-5.0,.4,40),crack(5.6,.3,-1.9,30),crack(10.1,-3.9,.1,30)]
    for (p,w) in list(cr[:8]):
        i=R.randrange(8,len(p)-8); cr.append(crack(*p[i],R.uniform(-3,3),R.randrange(8,18),w=w*.6))
    terrazzo_mesh("SHELL_floor_ground",GROUND,cracks=cr,patches=[(13.05,13.95,-1.95,-1.15),(22.3,23.6,1.0,1.6),(6.9,7.35,-2.4,-1.7)],col=Z["CONC"])
    terrazzo_mesh("SHELL_floor_upper",UPPER,[VOID],inlay=False,col=Z["UPPER"],z=Z1,mat="floor_up",band=.45)
    B=MX(); B.poly(offset_poly(UPPER,-.05),SF+.40,M["conc"],[VOID],up=False)
    for sd in (-1,1):                                           # thresholds at the ground shops, sub floor and dark boxes behind
        for k,(nm,s,x0,x1) in ct.STORES.items():
            if s!=sd: continue
            B.box((x0,x1),(s*SY,s*(SY+.2)),(-.02,.006),"brass",.003); B.box((x0-.3,x1+.3),(s*(SY+.2),s*(SY+ct.STORE_DEPTH+.6)),(-.06,-.012),"conc")
            y0,y1=s*(SY+.2),s*(SY+ct.STORE_DEPTH+.6); B.quad([(x0-.3,y1,-.01),(x1+.3,y1,-.01),(x1+.3,y1,SF+.4),(x0-.3,y1,SF+.4)],"dark")
            for x in (x0-.28,x1+.28): B.quad([(x,y0,-.01),(x,y1,-.01),(x,y1,SF+.4),(x,y0,SF+.4)],"dark")
        for k,(nm,s,x0,x1) in ct.UPPER_STORES.items():
            if s!=sd: continue
            y0,y1=s*(UY+.2),s*(UY+ct.STORE_DEPTH+.6); B.box((x0-.25,x1+.25),(y0,y1),(Z1-.06,Z1-.002),"conc"); B.quad([(x0-.3,y1,Z1),(x1+.3,y1,Z1),(x1+.3,y1,CE),(x0-.3,y1,CE)],"dark"); B.quad([(x0-.3,y0,CE-.3),(x1+.3,y0,CE-.3),(x1+.3,y1,CE-.3),(x0-.3,y1,CE-.3)],"dark")
            for x in (x0-.24,x1+.24): B.quad([(x,y0,Z1),(x,y1,Z1),(x,y1,CE),(x,y0,CE)],"dark")
    B.obj("SHELL_slab",Z["UPPER"])

def edge_band(Z):
    """the gallery edge: plasterboard panels, rose laminate stripe, brass reveal, teal channel. Runs round the whole void"""
    B=MX(); P=VOID[::-1]                                          # walk so that the void is on the left
    for p,q,d,n,i in seg_iter(P,True,2.4,.005):
        if abs(p.x-ct.LANDING_X[0])<.01 and abs(q.x-ct.LANDING_X[0])<.01 and max(abs(p.y),abs(q.y))<1.7: pass
        dd=float(FL.up((p.x+q.x)/2,(p.y+q.y)/2)); o=R.gauss(0,.0018); a=lambda pt,off,z: (pt.x+n.x*off,pt.y+n.y*off,z)
        fallen=dd>.8 and R.random()<.35
        def slab(off0,off1,z0,z1,mat,ch=.004,j=0.0): B.beam(a(p,(off0+off1)/2+o,(z0+z1)/2+j),a(q,(off0+off1)/2+o+R.gauss(0,.001),(z0+z1)/2+j+R.gauss(0,.0015)),abs(off1-off0),z1-z0,mat,ch=ch)
        if not fallen: slab(-.05,.0,4.47,4.755,"fascia")
        else:                                                    # studs, a dangling panel, the slab edge behind
            slab(-.16,-.12,4.47,4.76,"conc",0)
            for t in (.08,.35,.62,.92): c=p.lerp(q,t); B.beam(a(c,-.06,4.46),a(c,-.06,4.76),.04,.05,"galv",up=(d.x,d.y,0))
        slab(-.05,.006,4.36,4.462,"rose_lo"); slab(-.05,.0,4.215,4.352,"fascia"); slab(-.05,.011,4.348,4.362,"brass",.002); slab(-.05,.011,4.460,4.472,"brass",.002)
        slab(-.10,.018,4.115,4.215,"teal"); slab(-.12,.030,4.755,4.80,"brass",.004)
    B.ribbon([(p[0],p[1]) for p in offset_poly(VOID,-.12)],SF-.02,Z1-.01,M["conc"],flip=True); B.obj("SHELL_edge_band",Z["UPPER"])

def ring_ok(outline,hole,m0,m1):
    o=offset_poly(outline,m0); h=offset_poly(hole,-m1); return lambda x,y: inside(o,x,y) and not inside(h,x,y)
TROFF=[]      # recessed fittings: (x,y,z,id,lit,open)
for k in ("B1","B2","B3","B4","B5","ESC"):
    for s in (-1,1): TROFF.append((ct.BANKS[k][0],s*4.8,SF,k+("_N" if s>0 else "_S"),True))
    for s in (-1,1): TROFF.append((ct.BANKS[k][0],s*5.4,CE,k,(k,s) in {("B5",1),("B4",-1),("B2",1),("B1",-1),("ESC",1)}))
def ceilings(Z):
    B,T,S=MX(),MX(),MX(); allh=[]
    # soffit below the galleries, z 4.2
    tr=[(x-.62,x+.62,y-.32,y+.32) for x,y,z,_,_ in TROFF if z==SF]
    allh+=[(*h,SF) for h in ceiling(B,T,-11.1,41.7,-9.0,9.0,SF,ring_ok(GROUND,VOID,.22,.40),FL.lo,SF+.40,wires=True,skip=tr) if h[0]>-10.6]
    # upper ceiling bay by bay between the portals
    tu=[(x-.62,x+.62,y-.32,y+.32) for x,y,z,_,_ in TROFF if z==CE]; okc=lambda x,y: abs(y)<UY-.2 and not (3.55<abs(y)<4.15)
    px=PORTALS+[X41+.15]
    for a,b in zip(px[:-1],px[1:]): w=b-a-.7; n=round(w/.6); x0=a+.35+(w-n*.6)/2; allh+=[(*h,CE) for h in ceiling(B,T,x0,x0+n*.6,-6.9,6.9,CE,okc,FL.up,10.9,skip=tu)]
    allh+=[(*h,CE) for h in ceiling(B,T,-10.5,7.5,-9.0,9.0,CE,lambda x,y,f=ring_ok(CEILING,SKY,.2,.42): f(x,y) and x>-10.4,FL.up,10.9)]
    allh+=[(*h,CE) for h in ceiling(B,T,-20.4,-10.8,-3.6,3.6,CE,lambda x,y: abs(y)<3.55,FL.up,10.9)]
    B.obj("SHELL_ceiling_tiles",Z["UPPER"]); T.obj("SHELL_ceiling_grid",Z["UPPER"])
    # portals and bulkheads
    for x in PORTALS:
        for y0,y1 in ((-UY,-2.4),(-2.396,2.396),(2.4,UY)):
            o=R.gauss(0,.002); S.box((x-.35,x+.35),(y0,y1),(9.06+o,CE+.12),"cream",.006); S.box((x-.20,x+.20),(y0,y1),(9.052+o,9.07),"mauve",.002)
        for s in (-1,1): S.box((x+s*.352-.004,x+s*.352+.004),(-UY,UY),(9.16,9.18),"brass"); S.box((x+s*.355-.006,x+s*.355+.006),(-UY,UY),(9.10,9.155),"turq",.002)
    for s in (-1,1):
        xs=[4.2]+PORTALS+[X41]
        for a,b in zip(xs[:-1],xs[1:]):
            if b-a<.9: continue
            S.box((a+(.35 if a>5 else 0),b-(.35 if b<41 else 0)),(s*3.62,s*4.10),(9.12+R.gauss(0,.002),CE+.12),"cream",.006); S.box((a+.35,b-.35),(s*3.612,s*3.622),(9.2,9.25),"rose_lo",.002)
        S.box((4.2,X41),(s*(UY-.24),s*UY),(9.2,CE+.1),"cream",.005)
    def border(path,z,w,dz,mat,closed=True,skipf=None):
        for p,q,d,n,i in seg_iter(path,closed,3.0,.003):
            if skipf and skipf(p,q): continue
            S.beam((p.x+n.x*w/2,p.y+n.y*w/2,z-dz/2+.06),(q.x+n.x*w/2,q.y+n.y*w/2,z-dz/2+.06),w,dz+.12,mat,ch=.005)
    border(GROUND,SF,.30,.05,"cream_lo",skipf=lambda p,q: max(p.x,q.x)<-10.6 or (p.x<-20)); border(offset_poly(VOID,-.10)[::-1],SF,.38,.06,"cream_lo")
    court=[p for p in CEILING if -10.6<p[0]<5]; border(CEILING,CE,.30,.10,"cream",skipf=lambda p,q: min(p.x,q.x)>4.0 or p.x<-10.6 and q.x<-10.6); border(offset_poly(SKY,-.02)[::-1],CE,.46,.14,"cream")
    for s in (-1,1): S.beam((ct.ANCHOR_X,s*(WEST_Y-.12),CE),(CX-_a,s*(WEST_Y-.12),CE),.25,.2,"cream",ch=.005)
    S.box((-10.75,-10.45),(-WEST_Y,WEST_Y),(9.0,CE+.1),"cream",.006)
    S.obj("SHELL_bulkheads",Z["UPPER"])
    import json; json.dump([[round(float(x),3),round(float(y),3),float(z),round((4.5 if z<5 else 10.0)-z,2)] for x,y,d,z in allh],open(ct.out('SHELL','holes.json'),'w')); print('holes',len(allh)); plenum(Z,allh); return allh

def plenum(Z,holes):
    D=MX(); q=[(-21,-9.6),(41.5,-9.6),(41.5,9.6),(-21,9.6)]
    WD=(-19.95,-16.6,1.25,3.9)                                     # hole in the roof deck for the west rooflight (zone_d.westlight), closed by SHELL_westlid until f699
    D.poly(q,11.05,"deck" and M["deck"],[SKY,[(WD[0],WD[2]),(WD[1],WD[2]),(WD[1],WD[3]),(WD[0],WD[3])]],up=False)
    for i in range(int(62/.3)):
        x=-20.9+i*.3
        if -7.6<x<4.6:
            for s in (-1,1): D.box((x,x+.12),(s*6.2,s*9.5),(11.0,11.05),"deck")
        elif WD[0]-.12<x<WD[1]: D.box((x,x+.12),(-9.5,WD[2]),(11.0,11.05),"deck"); rs=R.getstate(); D.box((x,x+.12),(WD[3],9.5),(11.0,11.05),"deck"); R.setstate(rs)
        else: D.box((x,x+.12),(-9.5,9.5),(11.0,11.05),"deck")
    for x in np.arange(-19.6,41,1.6):                              # open web joists
        ys=[(-9.5,9.5)] if not -8<x<5 else [(-9.5,-6.3),(6.3,9.5)]
        for a,b in ys:
            for z in (10.95,10.55): D.box((x-.03,x+.03),(a,b),(z-.02,z+.02),"steelrust")
            n=int((b-a)/.55);
            for k in range(n): y=a+k*(b-a)/n; w=(b-a)/n; D.beam((x,y,10.55 if k%2 else 10.95),(x,y+w,10.95 if k%2 else 10.55),.016,.016,"steelrust")
    def duct(p,q,w,h,mat="galv"):
        P,Q=Vector(p),Vector(q); L=(Q-P).length; n=max(1,int(L/1.4))
        for i in range(n): a,b=P.lerp(Q,i/n),P.lerp(Q,(i+1)/n); D.beam(a,b,w,h,mat,ch=.01); D.beam(b-(Q-P)/L*.02,b+(Q-P)/L*.02,w+.05,h+.05,mat)
    for y in (-1.9,5.5): duct((5.2,y,10.05),(41,y,10.05),.8,.42)
    duct((5.2,-5.8,10.0),(41,-5.8,10.0),.45,.45,"foil")
    for x in np.arange(8,41,3.1): duct((x,-1.5,10.05),(x,R.choice((2.2,3.2)),9.95),.3,.3,"foil")
    for y,mt,r in ((.6,"redpipe",.045),(-4.6,"redpipe",.03),(4.7,"redpipe",.03),(2.7,"galv",.02),(2.85,"galv",.02),(-3.0,"galv",.02)): D.tube([(5,y,9.85),(41,y,9.85)],r,mt,8)
    for x in np.arange(6.5,41,3.0):
        D.tube([(x,-6.6,9.83),(x,6.6,9.83)],.018,"redpipe",6)
        for y in (-5.0,-1.5,1.5,5.0): D.tube([(x,y,9.83),(x,y,CE-.012)],.011,"redpipe",6); D.lathe([(.032,0),(.030,-.006),(.012,-.010),(.010,-.028),(.022,-.030),(.022,-.033),(0,-.033)],(x,y,CE),"brass" and M["brass"],12)
    for a in np.arange(0,2*math.pi,math.pi/4)+.39: D.tube([(CX+7.7*math.cos(a),7.7*math.sin(a),9.8),(CX+7.7*math.cos(a+math.pi/4),7.7*math.sin(a+math.pi/4),9.8)],.03,"redpipe",8); D.beam((CX+8.3*math.cos(a),8.3*math.sin(a),10.0),(CX+8.3*math.cos(a+math.pi/4),8.3*math.sin(a+math.pi/4),10.0),.5,.4,"galv",ch=.01)
    # below the slab: conduit, pipes, junction boxes
    for y in (4.2,5.3,-4.4,-5.5): D.tube([(4.5,y,4.45),(41,y,4.45)],.012 if abs(y)>5 else .024,"galv" if abs(y)>5 else "redpipe",6)
    for x in np.arange(6,41,2.4):
        for s in (-1,1): D.tube([(x,s*3.9,4.50),(x,s*5.9,4.50)],.011,"galv",6); D.box((x-.05,x+.05),(s*4.9,s*5.0),(4.44,4.50),"galv",.003)
    for x,y,d,z in holes:                                         # what hangs out of the holes
        r=R.random(); top=10.0 if z>5 else 4.5
        if r<.22: cable(D,(x-.2,y-.1,top),(x+.25,y+.15,top),R.uniform(top-z,top-z+.55 if z<5 else top-z+1.0),R.choice((.003,.004,.006)),R.choice(("cable","black","cable")))
        elif r<.34:
            L=R.uniform(.05,.5); w=R.uniform(.12,.3); v=[(x+(i/5-.5)*.5,y+(k-.5)*w+R.gauss(0,.02),z+.12-L*(1-abs(i/5-.5)*1.2)*(1 if 0<i<5 else .1)+R.gauss(0,.02)) for i in range(6) for k in (0,1)]; D.add(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(5)],"insul",smooth=True)
        elif r<.40: D.tube([(x,y,top),(x+.05,y,z+.05),(x+.09,y+.04,z-R.uniform(.05,.3))],.007,"galv",6)
    D.obj("SHELL_plenum",Z["UPPER"])

def walls(Z):
    B=MX(); PL=MX(); TI=MX()
    W=lambda p,q,z0,z1,m,ops=(),s=1: B.wall(p,q,z0,z1,.2,M[m],ops,side=s)
    for s in (-1,1):
        ops=[(x0-NICHE_X[1],x1-NICHE_X[1],0,OPEN_H) for k,(nm,sd,x0,x1) in ct.STORES.items() if sd==s]; ops.append((31.2-NICHE_X[1],36.4-NICHE_X[1],0,2.75))
        W((NICHE_X[1],s*SY),(X41,s*SY),0,SF+.4,"peach_lo",ops,s); W((NICHE_X[1],s*UY),(NICHE_X[1],s*SY),0,SF+.4,"peach_lo",(),s); W((NICHE_X[0],s*UY),(NICHE_X[1],s*UY),0,SF+.4,"rose_lo",[(1.25,2.35,0,2.3)],s)
        W((CX+_h,s*_a),(NICHE_X[0],s*UY),0,SF+.4,"peach_lo",(),s); W((CX-_h,s*_a),(CX+_h,s*_a),0,SF+.4,"peach_lo",[(.7,2*_h-.7,0,2.9)],s); W((CX-_a,s*WEST_Y),(CX-_h,s*_a),0,SF+.4,"peach_lo",(),s); W((ct.ANCHOR_X,s*WEST_Y),(CX-_a,s*WEST_Y),0,CE+.1,"peach",(),s)
        uo=[(x0-NICHE_X[0],x1-NICHE_X[0],Z1,UP_OPEN[1]) for k,(nm,sd,x0,x1) in ct.UPPER_STORES.items() if sd==s]+[(35.0-NICHE_X[0],38.2-NICHE_X[0],Z1,UP_OPEN[1])]
        W((NICHE_X[0],s*UY),(X41,s*UY),Z1,CE+.1,"peach",uo,s)
        W((CX+_h,s*_a),(NICHE_X[0],s*UY),Z1,CE+.1,"peach",(),s); W((CX-_h,s*_a),(CX+_h,s*_a),Z1,CE+.1,"peach",[(.7,2*_h-.7,Z1,UP_OPEN[1])],s); W((CX-_a,s*WEST_Y),(CX-_h,s*_a),Z1,CE+.1,"peach",[(1.4,5.6,Z1,UP_OPEN[1])],s)
        # upper fascia band over the shops: stripe + reveal, base boards
        xs=[NICHE_X[0]+.05]+sorted(v for k,(n_,sd,a,b) in ct.UPPER_STORES.items() if sd==s for v in (a,b))+[35.0,38.2,X41]
        for a,b in zip(xs[::2],xs[1::2]):
            if b-a>.05: PL.box((a,b),(s*UY,s*(UY-.014)),(Z1,Z1+.14),"rubber",.003)
        for a in np.arange(NICHE_X[0]+.02,X41-.1,2.4):
            b=min(a+2.396,X41); PL.box((a,b),(s*UY,s*(UY-.016+R.gauss(0,.001))),(7.62,7.70),"brass",.002); PL.box((a,b),(s*UY,s*(UY-.05+R.gauss(0,.0015))),(7.52,7.62),"teal",.004); PL.box((a,b),(s*UY,s*(UY-.02)),(8.72,8.80),"mauve",.003)
    W((X41,-SY),(X41,SY),0,SF+.4,"peach_lo",[(1.0,3.0,0,2.3)],-1)
    # ground fascia band over the shops (sign zone)
    for s in (-1,1):
        for a in np.arange(NICHE_X[1],X41-.05,2.0):
            b=min(a+1.996,X41); j=lambda: R.gauss(0,.0012)
            PL.box((a,b),(s*SY,s*(SY-.055+j())),(3.05,3.95),"cream_lo",.004); PL.box((a,b),(s*SY,s*(SY-.065+j())),(2.95,3.046),"teal_lo",.004); PL.box((a,b),(s*SY,s*(SY-.062+j())),(3.955,4.02),"brass",.003); PL.box((a,b),(s*SY,s*(SY-.05+j())),(4.022,4.14),"rose_lo",.003)
    # piers: white tile, teal line, rose top row
    acc=lambda i,j,k,m: "tile_t" if j in (6,13) else "tile_r" if j==14 else None
    pier={-1:[(8.0,8.9),(15.3,15.8),(18.0,18.4),(24.4,24.9),(29.3,31.2),(36.4,37.6)],1:[(8.0,8.6),(11.4,12.0),(19.0,19.4),(21.6,22.0),(29.0,31.2),(36.4,41.5)]}
    for s in (-1,1):
        for a,b in pier[s]:
            y=s*SY; tiles(TI,(a+.02,y),(b-.02,y),.12,2.93,.15 if b-a<1.2 else .15,accent=acc,dmg=.03+.10*float(FL.lo(a,s*5.5)),side=-s)
            PL.box((a,b),(y,y-s*.022),(0,.118),"stone",.005)
            for x in (a,b):                                       # steel corner guards
                PL.box((x-.001 if x==a else x-.026,x+.026 if x==a else x+.001),(y-s*.013,y-s*.0105),(.12,1.35),"alu",.0004)
                for z in (.2,.55,.9,1.28): PL.lathe([(0,.0015),(.004,.0012),(.0055,0)],(0,0,0),"alu" and M["alu"],8,M=Matrix.Translation((x+(.013 if x==a else -.013),y-s*.013,z))@Matrix.Rotation(s*math.pi/2,4,'X'))
        y=s*UY; tiles(TI,(NICHE_X[0]+.02,y),(NICHE_X[0]+1.2,y),.12,2.18,.15,accent=acc,dmg=.05,side=-s); tiles(TI,(NICHE_X[0]+2.42,y),(NICHE_X[1]-.02,y),.12,2.18,.15,accent=acc,dmg=.05,side=-s)
        for p,q in (((CX+_h,s*_a),(NICHE_X[0],s*UY)),((CX-_a,s*WEST_Y),(CX-_h,s*_a))): tiles(TI,p,q,.12,2.18,.15,accent=acc,dmg=.05,side=-s)
        for a,b in ((CX-_h,CX-_h+.7),(CX+_h-.7,CX+_h)): tiles(TI,(a,s*_a),(b,s*_a),.12,2.93,.15,accent=acc,dmg=.04,side=-s)
    path=[p for p in GROUND]; skipb=lambda p,q: abs(abs(p.y)-SY)<.01 and abs(abs(q.y)-SY)<.01
    for p,q,d,n,i in seg_iter(path,True,1.5,.002):
        if skipb(p,q) or (abs(p.x-X41)<.01 and abs(q.x-X41)<.01) or p.x<-20.4 and q.x<-20.4: continue
        if abs(abs(p.y)-_a)<.01 and abs(abs(q.y)-_a)<.01 and max(abs(p.x-CX),abs(q.x-CX))<_h-.6: continue
        if abs(abs(p.y)-UY)<.01 and abs(abs(q.y)-UY)<.01 and 5.2<(p.x+q.x)/2<6.8: continue
        PL.beam((p.x+n.x*.011,p.y+n.y*.011,.06),(q.x+n.x*.011,q.y+n.y*.011,.06),.022,.118,"stone",ch=.005)
    B.obj("SHELL_walls",Z["CONC"]); PL.obj("SHELL_wall_trim",Z["CONC"]); TI.obj("SHELL_wall_tiles",Z["CONC"])

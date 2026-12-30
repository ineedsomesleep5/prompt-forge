# continues build_food.py: eight counters, menus, piers, palm, islands. Local frame of a counter: x along the front, +y into the room, floor z=0
def tile_mat(name,c0,acc,lay=0):
    # lay 0 square tile, 1 brick bond, 2 big square tile, 3 upright finger tile
    m=Mat(name); X,Y,Zz=m.xyz(); w=wpos(m); tw,th=((.105,.105),(.205,.100),(.150,.150),(.050,.150))[lay]; v=Zz/th; u=X/tw+((v.floor()*.5).fract() if lay==1 else 0.0); fu,fv=u.fract(),v.fract(); gr=((((fu-.5).abs()-.5)*-tw).min(((fv-.5).abs()-.5)*-th)).lt(.0024); wn=m.n('TexWhiteNoise',noise_dimensions='2D'); m.L.new(m.vec(u.floor(),v.floor(),0.0),wn.inputs['Vector']); r=V(m.nt,wn.outputs[0]); band=v.floor(); isb=(band-(6,7,4,5)[lay]).abs().lt(.5); chk=((u.floor()+band)*.5).fract().gt(.25); c=m.mix(r*.5,lin(c0),lin('CFCBC0')); c=m.mix(isb,c,m.mix(chk,lin(acc),lin('E2DDD0'))); n=m.noise(2.2,4,.65,v=m.mapv(w,(1,1,.35))); c=m.mix(n.ss(.45,.75)*.65,c,lin('6B6358'),'MULTIPLY'); c=m.mix(gr,c,lin('56524C')); crk=r.gt(.965); c=m.mix(crk,c,lin('8A8376')); low=1-Zz.ss(0,.22); c=m.mix((low*.75*(n+.3)).clip(),c,lin('38332E')); return m.done(dusty(m,c,(n*.25+.16+gr*.5),1.0,h=gr*-1.2+crk*-1.0,bump=.0008))
def steel_mat():
    m=Mat('TABLE_steel'); w=wpos(m); n=m.noise(5,4,.6,v=w); s=m.noise(1.0,3,.6,v=m.mapv(scale=(4,300,300))); sp=m.noise(90,3,.6,v=w).ss(.66,.72); c=m.mix((n*.8+s*.3).ss(.4,.8),(.52,.51,.49,1),(.30,.27,.22,1)); c=m.mix(sp,c,(.12,.06,.03,1)); return m.done(dusty(m,c,s*.12+n*.2+.20,1.0,metal=(1-sp*.8)))
STEEL=steel_mat()
def plain(name,c,c2=None,r=.45,**k): m=Mat(name); w=wpos(m); n=m.noise(9,4,.6,v=w); return m.done(dusty(m,m.mix(n.ss(.35,.7),lin(c),lin(c2 or c)),r,1.0,**k))
BLACK=plain('TABLE_blackpl','1C1B1A','2E2B28',.4); CREAMP=plain('TABLE_creampl','D4CCBA','B5A98F',.42); WHITEP=plain('TABLE_whitepl','DEDACE','BDB5A2',.4); TEALP=plain('TABLE_tealpaint','2A6F70','58908A',.35); REDP=plain('TABLE_redpl','A83C32','C27A66',.4); OAKP=plain('TABLE_oakp','6E4228','875838',.5); PAPER=plain('TABLE_paper','D9D4C6','C2B9A4',.8); TRAY=plain('TABLE_tray','8C4A3A','A9715C',.45); TRAY2=plain('TABLE_tray2','5C7E78','7D978E',.45); ROSE=plain('TABLE_rosep','B98583','CDA79C',.5)
def glass_mat():
    m=Mat('TABLE_guardglass'); w=wpos(m); n=m.noise(5,4,.65,v=w); fr=m.n('Fresnel'); fr.inputs[0].default_value=1.5; t=m.n('BsdfTransparent'); t.inputs[0].default_value=(.86,.90,.87,1); gl=m.n('BsdfGlossy'); m.set(gl.inputs['Roughness'],n*.12+.02); d=m.n('BsdfDiffuse'); d.inputs[0].default_value=(.290,.276,.250,1); up=up_of(m).abs(); return m.done(m.mixs((n.ss(.35,.8)*.30+up*.35+.05).clip(),m.mixs(V(m.nt,fr.outputs[0]),t,gl),d))
GLASS=glass_mat()
class PB:
    """parts by material -> one mesh"""
    def __init__(s): s.p={}
    def add(s,p,mat,loc=(0,0,0),rot=(0,0,0)): s.p.setdefault(mat.name,(mat,[]))[1].append(xf(p,loc,rot)); return s
    def box(s,x,y,z,mat,b=.003): s.add(rbox(x[1]-x[0],y[1]-y[0],z[1]-z[0],b,2),mat,((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2)); return s
    def tube(s,P,r,mat,n=10): v,f=tubes(np.asarray(P,float)[None],r,n); s.add((v,f),mat); return s
    def lathe(s,prof,mat,loc=(0,0,0),n=24,rot=(0,0,0)): s.add(lathe(np.array(prof,float),n),mat,loc,rot); return s
    def mesh(s,name,uv=None):
        vs,fs,mi,o=[],[],[],0
        for i,(mat,ps) in enumerate(s.p.values()):
            v,f=join(ps)
            for x in f: fs.append(x+o); mi.append(np.full(len(x),i))
            vs.append(v); o+=len(v)
        return mesh(name,np.concatenate(vs),fs,[m for m,_ in s.p.values()],mi=np.concatenate(mi))
W2=3.55
def counter_mesh(name,tile,style,seed):
    r=np.random.default_rng(seed); b=PB(); b.box((-W2,W2),(-.70,-.02),(.10,1.02),tile,.004); b.box((-W2+.01,W2-.01),(-.64,-.09),(0,.10),BLACK,.002); b.box((-W2-.01,W2+.01),(-.74,.02),(1.02,1.058),STEEL if style%2 else OAKP,.006)
    for y in (.09,.17,.25): b.tube([(-W2+.1,y,.865),(W2-.1,y,.865)],.0125,STEEL,10)          # tray slide
    for x in np.linspace(-W2+.35,W2-.35,6): b.box((x-.012,x+.012),(-.02,.27),(.835,.853),STEEL,.002)
    # sneeze guard: bent glass on brass posts over part of the counter
    g0,g1=(-W2+.25,.75) if style%3 else (-1.0,W2-.25); n=int((g1-g0)/.9)
    for i in range(n):
        xa,xb=g0+i*(g1-g0)/n+.012,g0+(i+1)*(g1-g0)/n-.012
        if style==2 and i==1: continue                                                       # one pane is gone
        t=np.linspace(0,1,12); yy=-.06-.22*t**2.2; zz=1.10+.40*np.sin(t*np.pi/2)**.9; v=np.concatenate([np.stack([np.full(12,x),yy,zz],1) for x in (xa,xb)]); b.add((v,np.array([[k,k+1,12+k+1,12+k] for k in range(11)])),GLASS)
    for i in range(n+1): x=g0+i*(g1-g0)/n; b.tube([(x,-.30,1.055),(x,-.30,1.50)],.009,STEEL,8); b.tube([(x,-.30,1.50),(x,-.05,1.12)],.006,STEEL,6)
    b.box((g0,g1),(-.36,-.22),(1.505,1.520),STEEL,.003)
    # back line: steel table, shelf, splash wall, equipment
    b.box((-W2+.1,W2-.1),(-2.75,-2.05),(.86,.90),STEEL,.004); b.box((-W2+.1,W2-.1),(-2.70,-2.10),(.28,.30),STEEL,.003)
    for x in np.linspace(-W2+.2,W2-.2,7): b.box((x-.02,x+.02),(-2.14,-2.10),(0,.86),STEEL,.002)
    b.box((-W2,W2),(-2.98,-2.90),(0,3.08),tile,.004); b.box((-2.6,1.4),(-2.88,-2.58),(1.62,1.645),STEEL,.003)
    for k in range(26): x=-2.5+k*.148; h=r.uniform(.10,.24); (b.lathe([(1e-3,0),(.05,0),(.05,h),(1e-3,h)],[STEEL,WHITEP,CREAMP,REDP][r.integers(4)],(x,-2.73+r.normal(0,.03),1.645),14) if r.random()<.78 else None)
    x=1.75; b.box((x-.25,x+.25),(-2.72,-2.15),(.90,1.62),STEEL,.012); b.box((x-.22,x+.22),(-2.16,-2.13),(1.24,1.58),REDP if style in (1,2,6) else TEALP,.006)      # soda tower
    for k in range(5): b.lathe([(.012,0),(.020,.05),(.012,.07)],BLACK,(x-.17+k*.085,-2.11,1.15),10)
    b.box((x-.24,x+.24),(-2.15,-1.98),(.90,.93),BLACK,.004)
    if style in (4,3,8):                                                                     # soft-serve machine
        x=-1.1; b.box((x-.24,x+.24),(-2.75,-2.12),(.90,1.70),STEEL,.02); b.box((x-.20,x+.20),(-2.13,-2.10),(1.38,1.62),ROSE,.006); [b.tube([(x+q,-2.08,1.36),(x+q,-2.04,1.20)],.014,BLACK,8) for q in (-.1,0,.1)]; b.box((x-.22,x+.22),(-2.12,-1.90),(1.0,1.02),STEEL,.004)
    if style==5:                                                                             # coffee brewer, two glass pots
        x=-1.0; b.box((x-.30,x+.30),(-2.70,-2.25),(.90,1.52),STEEL,.012); b.box((x-.30,x+.30),(-2.26,-1.98),(1.36,1.52),BLACK,.010); [b.lathe([(1e-3,0),(.075,0),(.085,.05),(.055,.13),(.06,.15),(.056,.15),(1e-3,.14)],BLACK,(x+q,-2.10,.93),20) for q in (-.14,.14)]
    # heat lamp rail over the pass
    b.box((-1.9,.1),(-1.30,-1.16),(2.02,2.06),STEEL,.004); [b.lathe([(.075,-.11),(.060,-.05),(.022,0),(.018,.02),(1e-3,.02)],REDP if style%2 else STEEL,(q,-1.23,2.02),18) for q in np.linspace(-1.7,-.1,5)]; [b.tube([(q,-1.23,2.06),(q,-1.23,3.08)],.006,BLACK,6) for q in (-1.8,0)]
    # on the counter: till with an open drawer, straws, napkins, cups, trays, a bell, papers
    x=W2-.9 if style%2 else -W2+1.1; tl=-.38; b.box((x-.20,x+.20),(tl-.22,tl+.20),(1.058,1.17),CREAMP,.008); b.add(rbox(.34,.22,.11,.012),CREAMP,(x,tl-.06,1.235),(-.45,0,0)); b.box((x-.10,x+.10),(tl-.16,tl-.12),(1.27,1.38),BLACK,.006); b.box((x-.185,x+.185),(tl-.52,tl-.20),(1.066,1.072),BLACK,.001); b.box((x-.19,x+.19),(tl-.535,tl-.52),(1.062,1.13),CREAMP,.003); [b.box((x-.18+q*.09,x-.176+q*.09),(tl-.52,tl-.22),(1.07,1.11),BLACK,.0008) for q in range(5)]
    for k in range(18): b.box((x-.10+.075*np.floor(k/6),x-.10+.075*np.floor(k/6)+.05),(tl-.13-.012*(k%6),tl-.115-.012*(k%6)),(1.29-.002*k,1.30-.002*k),WHITEP,.001) if 0 else None
    for q,mt_ in ((-.62,STEEL),(.48,STEEL)): b.lathe([(1e-3,0),(.048,0),(.048,.20),(.030,.23),(1e-3,.235)],mt_,(x*.35+q,-.33,1.058),20); [b.tube([(x*.35+q+r.normal(0,.016),-.33+r.normal(0,.016),1.2),(x*.35+q+r.normal(0,.035),-.33+r.normal(0,.035),1.30+r.uniform(0,.06))],.003,[REDP,WHITEP,TEALP][j%3],5) for j in range(9)]
    b.box((x*.35-.12,x*.35+.02),(-.42,-.27),(1.058,1.20),STEEL,.006); b.box((x*.35-.105,x*.35+.005),(-.29,-.262),(1.08,1.16),PAPER,.002)
    for s,xx in ((1,-x*.55),(-1,-x*.55+.20)):
        for k in range(int(r.integers(5,13))): b.lathe([(.026,0),(.036,.085),(.038,.087)],WHITEP if s>0 else ROSE,(xx,-.46,1.058+.0+k*.011),16)
    for k in range(int(r.integers(6,16))): b.add(rbox(.42,.30,.010,.004,1),[TRAY,TRAY2][(k*7+style)%5>2],(-x*.85+r.normal(0,.006),-.20+r.normal(0,.006),1.066+k*.0125),(0,0,r.normal(0,.03)))
    b.lathe([(1e-3,0),(.032,0),(.032,.006),(.028,.02),(.010,.034),(1e-3,.036)],STEEL,(x-.36,-.16,1.058),18)
    for k in range(5): b.add(rbox(.12,.18,.0012,.0004,1),PAPER,(r.uniform(-2.5,2.5),r.uniform(-.55,-.10),1.0592+k*.0004),(0,0,r.uniform(0,6.28)))
    s=np.linspace(0,1,26); xx=x+.27; P=np.stack([xx+.05*np.sin(s*3),-.30+.33*np.clip(s*1.5,0,1),1.062-.55*np.clip(s*1.8-.9,0,1)**1.2+.012*np.sin(s*22)*(s>.5)],1); w=np.array([.029,0,0]); v=np.concatenate([P-w,P+w]); b.add((v,np.array([[k,k+26,k+27,k+1] for k in range(25)])),PAPER)     # receipt roll hanging over the edge
    return b.mesh(name)
def menu_mat():
    m=Mat('TABLE_menu'); uv=m.co('UV'); c=m.img(TEX+'/menus.jpg',v=uv,ext='EXTEND'); lit=ct.lit_node(m.nt); U,V_,_=m.xyz(uv); y=(V_*8).fract(); tb=((y-.5)*np.pi*1.0).cos()*.35+.72; hot=m.noise(3,2,.5); d=m.noise(20,4,.65,v=wpos(m)); film=1-d.ss(.45,.8)*.35-(1-y.ss(.0,.16))*.45
    b=m.bsdf(Base_Color=m.mix(.65,c,(.30,.28,.24,1)),Roughness=.38,Emission_Color=c); m.set(b.inputs['Emission Strength'],V(m.nt,lit.outputs['Fac'])*tb*(hot*.5+.75)*film*.70); return m.done(b)
MENU=menu_mat(); tubeM=__import__('lampmat').tube()
def panel_quad(k,slots,wp=.80,h=.80):
    v,f,uv=[],[],[]
    for s in slots:
        x0=2.8-(s+1)*wp; o=len(v); a=rng.normal(0,.004); v+=[(x0+.012,0,.012+a),(x0+wp-.012,0,.012-a),(x0+wp-.012,0,h-.012-a),(x0+.012,0,h-.012+a)]; f.append((o,o+1,o+2,o+3)); u0,u1=s/7,(s+1)/7; v0,v1=1-(k+1)/8,1-k/8; uv+=[(u1-.001,v0+.002),(u0+.001,v0+.002),(u0+.001,v1-.002),(u1-.001,v1-.002)]
    return np.array(v),np.array(f),np.array(uv)
GONE={0:5,2:1,5:4,7:6}; WEAK={1:4,3:2,4:3,6:0}                                               # a missing panel, a panel whose own tube flickers or is dead
CP=[(45.5,12,np.pi),(53.5,12,np.pi),(61.5,12,np.pi),(65.5,6,np.pi/2),(65.5,-6,np.pi/2),(61.5,-12,0),(53.5,-12,0),(45.5,-12,0)]
ACC=['94423A','2F6B50','A8522E','A8607F','2A7072','A83A34','B06A30','66703C']
nm=__import__('PIL') if 0 else None
def text_mesh(name,t,font,size,mat,depth=.02):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=t; cu.font=bpy.data.fonts.load('{{FONTS}}/'+font,check_existing=True); cu.size=size; cu.extrude=depth; cu.bevel_depth=.003; cu.bevel_resolution=1; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.resolution_u=5; o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o); me.name=name; bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(mat); return me
GREENP=plain('TABLE_greenp','2B4A35','4E6A4E',.4); PLUMP=plain('TABLE_plump','6E3F62','8A6480',.4)
NAMES=[("NOODLE TERRACE",'GOUDYSTO.TTF',.30,REDP),("SLICE HARBOR",'COOPBL.TTF',.50,GREENP),("BURGER ORCHARD",'BAUHS93.TTF',.56,REDP),("SWEET DRIFT",'ERASBD.TTF',.54,PLUMP),("EASTLIGHT COFFEE",'ERASDEMI.TTF',.44,TEALP),("FRANKLY YOURS",'BERNHC.TTF',.52,REDP),("TACO MIRADERA",'SHOWG.TTF',.48,REDP),("SPUD JUNCTION",'COOPBL.TTF',.48,GREENP)]
def lit_letters(name,col,glow,stren):
    # plastic channel letters with old tubes behind them: hot in the middle, brown at the edges, dirt on top
    m=Mat(name); w=wpos(m); lit=ct.lit_node(m.nt); n=m.noise(2.6,3,.6,v=w); d=m.noise(30,4,.65,v=w); b=m.bsdf(Base_Color=m.mix(d.ss(.45,.8)*.5,lin(col),lin('4A4640')),Roughness=.4); b.inputs['Emission Color'].default_value=lin(glow); m.set(b.inputs['Emission Strength'],V(m.nt,lit.outputs['Fac'])*(n.ss(.25,.75)*.75+.25)*(1-d.ss(.5,.85)*.6)*stren); return m.done(b)
LITN={2:('A83C32','E2482E',1.5),4:('2A7072','7FD8CC',1.5),6:('B5502A','F0843A',1.3)}
for k,(x,y,a) in enumerate(CP):
    t=tile_mat(f'TABLE_tile_{k}',['DEDACE','D9D6CC','CFD6D2','DEDACE','D8D9D2','DCCFC4','DAD2BE','D6D8CC'][k],ACC[k],[0,1,2,3,1,0,3,2][k]); M4=Matrix.Translation((x,y,Z))@Matrix.Rotation(a,4,'Z'); q=obj(f'TABLE_counter_{k+1}',counter_mesh(f'TABLE_counter_{k+1}',t,k+1,k),F); q.matrix_world=M4
    fr=PB(); fr.box((-2.85,2.85),(-.20,-.02),(2.22,2.255),STEEL,.004); fr.box((-2.85,2.85),(-.20,-.02),(3.065,3.10),STEEL,.004); [fr.box((xx-.012,xx+.012),(-.06,.004),(2.25,3.07),STEEL,.002) for xx in np.linspace(-2.8,2.8,8)]; fr.box((-2.85,2.85),(-.205,-.195),(2.23,3.09),WHITEP,.001); fr.box((-W2,W2),(-.45,-.21),(2.24,3.10),plain(f'TABLE_soffit_{k}',ACC[k],'857C70',.6),.004)
    o=obj(f'TABLE_menuframe_{k+1}',fr.mesh(f'TABLE_menuframe_{k+1}'),F); o.matrix_world=M4; ev=f'MENU_{k+1:02d}'; g_=GONE.get(k); w_=WEAK.get(k); sl=[s for s in range(7) if s not in (g_,w_)]
    v,f,uv=panel_quad(k,sl); o=obj(f'TABLE_menu_{k+1}',mesh(f'TABLE_menu_{k+1}',v,f,[MENU],uv=uv,smooth=False),F); o.matrix_world=M4@Matrix.Translation((0,-.018,2.262)); ct.tag_lamp(o,ev,'sign',1.0); o['ct_rgb']=(1.0,.86,.66)
    if w_ is not None: v,f,uv=panel_quad(k,[w_]); o=obj(f'TABLE_menu_{k+1}_weak',mesh(f'TABLE_menu_{k+1}_weak',v,f,[MENU],uv=uv,smooth=False),F); o.matrix_world=M4@Matrix.Translation((0,-.018,2.262)); ct.tag_lamp(o,ev,'sign',.6); o['ct_fate']='flutter' if k in (1,4,6) else 'dead'; o['ct_lamp']=0
    if g_ is not None:                                                                       # no film: you see the two bare tubes and the yellowed back
        for j in (0,1): v,f=lathe(np.array([(1e-3,0),(.013,0),(.013,.74),(1e-3,.74)]),12); v=v[:,[2,1,0]]-np.array([.37,0,0]); o=obj(f'TABLE_menu_{k+1}_tube{j}',mesh(f'TABLE_menutube_{k}{j}',v,f,[tubeM]),F); o.matrix_world=M4@Matrix.Translation((2.4-g_*.8,-.12,2.46+j*.36)); ct.tag_lamp(o,ev,'tube',.3); o['ct_lamp']=0; o['ct_fate']='ok' if j else 'ends'
    n_,fo,sz,mt_=NAMES[k]; tm=text_mesh(f'TABLE_name_{k+1}',n_,fo,sz,mt_,.028); o=obj(f'TABLE_name_{k+1}',tm,F); o.matrix_world=M4@Matrix.Translation((0,.030,3.52))@Matrix.Rotation(np.pi/2,4,'X')@Matrix.Rotation(np.pi,4,'Y')
    if k in LITN: tm.materials.clear(); tm.materials.append(lit_letters(f'TABLE_letters_{k}',*LITN[k])); ct.tag_lamp(o,ev,'sign',.3); o['ct_lamp']=0
# the coffee counter: one amber lamp on the brewer is on
o=obj('TABLE_brewer_led',mesh('TABLE_brewer_led',*lathe(np.array([(1e-3,.004),(.006,.002),(.006,0)]),12),[__import__('lampmat').led((1,.38,.04))]),F); o.matrix_world=Matrix.Translation((65.5,-6,Z))@Matrix.Rotation(np.pi/2,4,'Z')@Matrix.Translation((-.78,-1.978,1.44))@Matrix.Rotation(-np.pi/2,4,'X'); ct.tag_lamp(o,'ALWAYS','led',.1); o['ct_lamp']=0
# ---------------------------------------------------------------- piers between the counters, up to the bulkhead, with a stepped sconce
pt=tile_mat('TABLE_tile_pier','DCD7CA','8E6C8A'); pb=PB(); pb.box((-.33,.33),(-.33,.33),(0,3.10),pt,.012); pb.box((-.36,.36),(-.36,.36),(0,.14),OAKP,.006); pb.box((-.37,.37),(-.37,.37),(2.94,3.10),TEALP,.01)
for i,(w,z0,z1) in enumerate(((.20,2.02,2.14),(.26,2.15,2.28),(.32,2.29,2.44))): pb.box((-w/2,w/2),(.33,.42+.03*i),(z0,z1),ROSE if i%2 else CREAMP,.01)
pm=pb.mesh('TABLE_pier')
for x,y,a in [(x,12.0*s,(np.pi if s>0 else 0)) for x in (49.5,57.5) for s in (1,-1)]+[(65.5,0,np.pi/2),(65.35,11.85,.75*np.pi),(65.35,-11.85,np.pi/4),(41.95,11.85,-.75*np.pi),(41.95,-11.85,-np.pi/4)]: o=obj('TABLE_pier_i',pm,F); o.matrix_world=Matrix.Translation((x,y,Z))@Matrix.Rotation(a,4,'Z')
# ---------------------------------------------------------------- condiment island and bins
def island():
    b=PB(); b.box((-.75,.75),(-.38,.38),(.10,.92),tile_mat('TABLE_tile_isl','DEDACE','2A7072'),.006); b.box((-.70,.70),(-.33,.33),(0,.10),BLACK,.002); b.box((-.79,.79),(-.42,.42),(.92,.955),OAKP,.008); r=np.random.default_rng(3)
    for k,x in enumerate((-.55,-.40,-.25)): b.lathe([(1e-3,0),(.05,0),(.05,.16),(.018,.19),(.014,.25),(1e-3,.25)],[REDP,CREAMP,BLACK][k],(x,.18,.955),18); b.tube([(x,.18,1.20),(x,.18,1.24),(x,.26,1.23)],.006,STEEL,8)
    for x in (.05,.30,.55): b.box((x-.055,x+.055),(-.08,.08),(.955,1.12),STEEL,.008); b.box((x-.045,x+.045),(.078,.084),(.98,1.09),PAPER,.002)
    for k in range(16): b.lathe([(.040,0),(.043,.012)],WHITEP,(-.45,-.2,.955+k*.004),16)
    [b.box((-.15+.12*k,-.05+.12*k),(-.30,-.12),(.955,1.02),STEEL,.004) for k in range(5)]; return b.mesh('TABLE_island')
obj('TABLE_island',island(),F,loc=(60.6,.4,Z),rot=(0,0,1.5))
def binm():
    b=PB(); b.box((-.28,.28),(-.28,.28),(0,1.06),OAKP,.01); b.box((-.30,.30),(-.30,.30),(1.06,1.10),TEALP,.01); b.box((-.19,.19),(.281,.290),(.74,.96),CREAMP,.004); b.box((-.15,.15),(.288,.296),(.78,.92),BLACK,.004); b.box((-.27,.27),(-.27,.27),(1.10,1.115),STEEL,.003)
    r=np.random.default_rng(6); [b.add(rbox(.42,.30,.010,.004,1),[TRAY,TRAY2][k%3==0],(r.normal(0,.008),r.normal(0,.008),1.122+k*.0125),(0,0,r.normal(0,.05))) for k in range(9)]; return b.mesh('TABLE_bin')
bm_=binm()
for x,y,a in ((49.5,10.95,np.pi),(57.5,-10.95,0),(64.35,1.35,np.pi/2),(43.0,8.7,-np.pi/2),(48.55,3.62,-2.2)): obj('TABLE_bin_i',bm_,F,loc=(x,y,Z),rot=(0,0,a))
with bpy.data.libraries.load(OUT+'/cup.blend') as (s_,d_): d_.objects=['CUP_crushed2','CUP_dusty']
for o,l,rr in ((d_.objects[0],(48.55-.05,3.62-.04,Z+1.122+9*.0125),.6),(d_.objects[1],(60.35,.1,Z+.956),2.)): F.objects.link(o); o.location=l; o.rotation_euler=(0,0,rr); o.name='TABLE_oldcup_'+o.name
# ---------------------------------------------------------------- neon palm: pink trunk, eight green fronds, on a real planter
px,py=ct.PALM; Mp=neon.plane(origin=(px,py,Z),right=(.79,-.61,0),up=(0,0,1));
tr=[]
for s in (-1,1): z=np.linspace(.62,2.55,26); w=.115-.045*(z-.62)/1.93; cx=.10*np.sin((z-.62)*1.05); tr.append([[(float(c+s*w_),float(q)) for c,w_,q in zip(cx,w,z)]])
rg=[[[(float(.10*np.sin((q-.62)*1.05)+d*(.115-.045*(q-.62)/1.93)*.86),float(q+.05*(1-abs(d)))) for d in np.linspace(-1,1,9)]] for q in np.arange(.80,2.5,.21)]
neon.sign('TABLE_palm_trunk',tr+rg,'pink','PALM',F,Mp,r=.0075,lift=.045)['ct_power']=.75
hx0,hz0=float(.10*np.sin(1.93*1.05)),2.60
FR=[(-104,.98,.62),(-72,1.12,.52),(-42,1.18,.40),(-14,1.10,.20),(14,1.10,-.20),(42,1.18,-.40),(72,1.12,-.52),(104,.98,-.62)]
rib=[]; A_=np.array(Mp); w3=lambda P,d:(np.c_[P,np.zeros(len(P))]@A_[:3,:3].T+A_[:3,3]+A_[:3,2]*d)
for i,(an,L,cv) in enumerate(FR):
    # one bent glass tube per frond: out along the smooth upper edge, back in shallow bites along the lower one. Air between the fronds
    a=np.radians(90-an); s=np.linspace(0,1,34); X_=hx0+.10*np.cos(a)+np.cumsum(np.cos(a+cv*2.1*s))*L/34; Z_=hz0+.10*np.sin(a)+np.cumsum(np.sin(a+cv*2.1*s))*L/34; T_=np.stack([np.gradient(X_),np.gradient(Z_)],1); T_/=np.linalg.norm(T_,axis=1,keepdims=True); N_=np.stack([-T_[:,1],T_[:,0]],1)*(1 if cv>=0 else -1); w=.085*np.sin(np.pi*np.clip(s*.97+.03,0,1)**.8)+.004
    up=[(float(X_[k]+N_[k,0]*-w[k]*.55),float(Z_[k]+N_[k,1]*-w[k]*.55)) for k in range(34)]; lo=[(float(X_[k]+N_[k,0]*w[k]*(1.15 if (k//3)%2 else .45)),float(Z_[k]+N_[k,1]*w[k]*(1.15 if (k//3)%2 else .45))) for k in range(33,0,-1)]
    neon.sign(f'TABLE_frond_{i+1}',[[up+[(float(X_[-1]+T_[-1,0]*.03),float(Z_[-1]+T_[-1,1]*.03))]+lo]],'green',f'FROND_{i+1:02d}',F,Mp,r=.0065,lift=.045)['ct_power']=.16
    rib.append(w3(np.stack([np.r_[hx0,X_[::3]],np.r_[hz0,Z_[::3]]],1),-.004))
b=PB(); b.lathe(round_prof([(1e-3,0),(.52,0),(.56,.06),(.56,.42),(.60,.44),(.60,.50),(.53,.50),(.52,.40),(1e-3,.38)],.012,3),tile_mat('TABLE_tile_palm','DEDACE','8E6C8A') if 0 else TEALP,(0,0,0),64); tz=np.linspace(.36,2.62,30); b.tube(np.stack([.0*tz,.0*tz,tz],1),.028,BLACK,12); obj('TABLE_palm_base',b.mesh('TABLE_palm_base'),F,loc=(px,py,Z))
z=np.linspace(.5,2.62,12); rb=PB(); rb.tube(w3(np.stack([.10*np.sin((z-.62)*1.05),z],1),-.02),.013,BLACK,8); [rb.tube(q,.0048,BLACK,6) for q in rib]; [rb.tube(w3(np.array([(float(.10*np.sin((q-.62)*1.05)-.13),float(q)),(float(.10*np.sin((q-.62)*1.05)+.13),float(q))]),-.004),.004,BLACK,6) for q in (.75,1.3,1.9,2.45)]; obj('TABLE_palm_ribs',rb.mesh('TABLE_palm_ribs'),F)

for f_ in list(bpy.data.fonts): bpy.data.fonts.remove(f_)

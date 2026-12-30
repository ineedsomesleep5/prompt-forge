# exec'd from build_food.py after counters.py: what stands on the tables and lies on the floor. Six shared meshes for the tables, a few for the floor
def crumple(r,n,seed,flat=.55):
    """a paper napkin balled in one hand: icosphere pushed along folded noise"""
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=n,radius=1); v=np.array([q.co[:] for q in bm.verts]); f=np.array([[q.index for q in p.verts] for p in bm.faces]); bm.free(); g_=np.random.default_rng(seed); h=np.ones(len(v))
    for k in range(9): a=g_.normal(size=3); a/=np.linalg.norm(a); h+=.16/(1+k*.35)*(np.abs(np.sin(v@a*(2.2+k*1.1)+g_.uniform(0,6)))-.6)
    v=v*h[:,None]*r*np.array([1.15,.95,flat]); v[:,2]-=v[:,2].min(); return v,f
SALT=plain('TABLE_saltglass','C9CCC6','A9A79C',.25); AMBER=plain('TABLE_amberglass','6A3A14','8A5220',.18); CARD=plain('TABLE_tentcard','C98F86','D8CDB4',.7)
def napkins(b,x,y,a):
    c,s=np.cos(a),np.sin(a); b.add(rbox(.105,.092,.125,.008),STEEL,(x,y,.0635),(0,0,a)); [b.add(rbox(.082,.0015,.098,.0005,1),PAPER,(x-s*q*.0468,y+c*q*.0468,.064),(0,0,a)) for q in (-1,1)]; b.add(rbox(.07,.045,.001,.0004,1),PAPER,(x-s*.052,y+c*.052,.052),(1.15,0,a))
def shaker(b,x,y,pep): b.lathe([(1e-3,0),(.0195,0),(.0205,.006),(.0165,.055),(.0165,.062)],BLACK if pep else SALT,(x,y,0),14); b.lathe([(.0178,.058),(.0178,.072),(.011,.081),(1e-3,.083)],STEEL,(x,y,0),14)
def pourer(b,x,y): b.lathe([(1e-3,0),(.034,0),(.036,.008),(.031,.105),(.031,.112)],SALT,(x,y,0),18); b.lathe([(.0325,.108),(.0325,.125),(.014,.138),(1e-3,.139)],STEEL,(x,y,0),18)
def squeeze(b,x,y,m_): b.lathe([(1e-3,0),(.029,0),(.030,.01),(.030,.118),(.021,.135),(.018,.142),(.0045,.190),(1e-3,.191)],m_,(x,y,0),16)
def tent(b,x,y,a):
    for s in (-1,1): b.add(rbox(.10,.0012,.15,.0004,1),CARD,(x-np.sin(a)*s*.022,y+np.cos(a)*s*.022,.074),(s*.29,0,a))
def ashtray(b,x,y): b.lathe([(1e-3,.004),(.036,.004),(.042,.022),(.050,.026),(.054,.020),(.052,0),(1e-3,0)],AMBER,(x,y,0),24)
YEL=plain('TABLE_yelpl','C79A2E','A98334',.4); SETS=[]
def cset(i):
    b=PB(); r=np.random.default_rng(50+i)
    if i==0: napkins(b,0,0,.2); shaker(b,-.004,.082,0); shaker(b,.040,.078,1)
    if i==1: pourer(b,-.02,0); shaker(b,.032,.022,0); shaker(b,.036,-.022,1); ashtray(b,-.01,-.092)
    if i==2: tent(b,0,0,.3); shaker(b,.03,.085,0); b.add(crumple(.026,3,4),PAPER,(-.03,-.085,0))
    if i==3: squeeze(b,-.034,.01,REDP); squeeze(b,.030,-.006,YEL); napkins(b,0,.10,-.1)
    if i==4: shaker(b,0,.02,1); b.add(crumple(.030,3,7),PAPER,(.02,-.05,0)); b.add(crumple(.021,3,9),PAPER,(-.03,-.08,0),(0,0,2))
    if i==5: napkins(b,0,.03,1.4); v,f=tubes(np.array([[(-.05,-.06,.004),(.0,-.075,.004),(.065,-.05,.0045)]]),.0032,6); b.add((v,f),REDP); ashtray(b,.01,-.10) if 0 else None
    # rest it on the dust: nothing floats
    return b.mesh(f'TABLE_set_{i}')
SETS=[cset(i) for i in range(6)]; g2=np.random.default_rng(77); T_=[o for o in F.objects if o.name.startswith('TABLE_table_i')]; ns=0
for o in T_:
    if g2.random()<.26: continue
    k=o.data.name.split('_t_')[1][:-1]; p=Vector((g2.normal(0,.05),(1 if g2.random()<.5 else -1)*.285,0)) if k=='sq' else Vector((0,g2.normal(0,.03),0)); q=obj(f'TABLE_set_i{ns}',SETS[g2.integers(6)],F); ns+=1
    q.matrix_world=o.matrix_world@Matrix.Translation(p+Vector((0,0,.7400)))@Matrix.Rotation((0 if k!='sq' else np.pi/2)+g2.normal(0,.25),4,'Z')
# floor: balled napkins, a tray someone dropped, straws, a crushed cup. Not under the lens path centre line only because nobody drops things there
NB=[mesh(f'TABLE_ball_{i}',*crumple(.034-.004*i,3,20+i),[PAPER]) for i in range(3)]; m=Mat('TABLE_tray_dropped'); w=wpos(m); n=m.noise(9,4,.6,v=w); TRF=m.done(dusty(m,m.mix(n.ss(.35,.7),lin('7E3E30'),lin('9A5F4C')),.42,.50))      # fell lately: thin dust, its colour still shows
u=np.linspace(-1,1,25); U_,V2_=np.meshgrid(u,u,indexing='ij'); e=np.maximum(np.abs(U_),np.abs(V2_)); zt=.016*np.clip((e-.86)/.10,0,1)**1.5-.004*np.clip((e-.97)/.03,0,1); tv=np.stack([U_*.21*(1-.05*np.abs(V2_)**6),V2_*.15*(1-.05*np.abs(U_)**6),zt+.003],-1).reshape(-1,3); b=PB(); b.add((tv,grid_faces(25,25)),TRF); b.add((tv-np.array([0,0,.0028]),grid_faces(25,25)[:,::-1]),TRF); trm=b.mesh('TABLE_tray_floor')
b=PB(); b.tube([(-.10,0,.0035),(0,.004,.0035),(.10,-.003,.0035)],.0034,REDP,7); strw=b.mesh('TABLE_straw')
for i,(x,y) in enumerate(((52.45,-.35),(50.72,-1.95),(53.3,-2.1),(48.2,-1.75),(49.6,.62),(46.4,-2.9),(54.8,-1.1),(47.0,3.4),(50.2,-3.3),(44.2,-3.6))): obj(f'TABLE_ball_i{i}',NB[i%3],F,loc=(x,y,Z),rot=(0,0,i*2.4))
for i,(x,y,a) in enumerate(((52.75,-1.85,.4),(50.95,-.30,2.1),(49.1,-2.75,1.2),(53.8,-.2,2.9),(47.6,.95,.3))): obj(f'TABLE_straw_i{i}',strw,F,loc=(x,y,Z+.0002),rot=(0,0,a))
obj('TABLE_tray_i0',trm,F,loc=(53.55,-1.35,Z+.0055),rot=(0,0,.7)); obj('TABLE_tray_i1',trm,F,loc=(48.9,-3.15,Z+.0055),rot=(0,0,2.2)); q=d_.objects[0].copy(); F.objects.link(q); q.location=(50.35,-2.35,Z); q.rotation_euler=(0,0,2.3); q.name='TABLE_oldcup_floor'
from mathutils.bvhtree import BVHTree as _B                                            # a set that cuts into an upturned chair is taken away again
bpy.context.view_layer.update(); _t=lambda o:_B.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]); gone=0
for s_ in [o for o in F.objects if o.name.startswith('TABLE_set_i')]:
    ts=_t(s_)
    if any((c.matrix_world.translation-s_.matrix_world.translation).length<1.2 and ts.overlap(_t(c)) for c in F.objects if c.name.startswith('TABLE_chair')): bpy.data.objects.remove(s_); gone+=1
print('SETS',ns,'taken away',gone)

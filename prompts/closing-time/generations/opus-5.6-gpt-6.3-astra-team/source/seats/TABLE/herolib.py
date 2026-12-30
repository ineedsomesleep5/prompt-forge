"""Hero tabletop, dust, lint, pendant, coffee ripple. World coordinates come from ct.py."""
import sys; sys.path.insert(0,r"{{FOLDER}}/common")
import ct
from cuplib import *
S=.76
def ring_events():
    ev=[e for e in ct.events() if str(e.get('id','')).startswith('RING_')]
    if ev: return [(e['frame']-1)/ct.FPS for e in sorted(ev,key=lambda e:e['frame'])]
    return [52+.5*i for i in range(10)]
def rr_warp(x,y,r=.045):
    """square grid -> rounded square, only near the corners"""
    h=S/2; m=np.maximum(np.abs(x),np.abs(y))+1e-9; dx,dy=np.abs(x)/m,np.abs(y)/m            # point on the unit square
    # distance to rounded boundary along the ray
    lo=np.minimum(dx,dy); c=h-r; cor=lo*h>c
    A=1+lo*lo; B=-2*(c+c*lo); C=2*c*c-r*r; t=np.where(cor,(-B+np.sqrt(np.maximum(B*B-4*A*C,0)))/(2*A),h); k=t/h; w=np.clip((m/h-.55)/.45,0,1)**2
    f=1+(k-1)*w; return x*f,y*f
def table_top_mesh(name,mats,inner=.0011):
    def axis(lo,hi):                                                    # 1.1 mm across the clean ring, 3 mm on the inner table, 9 mm outside
        q=[-.38]
        while q[-1]<.38: p=q[-1]; o=max(lo-p,p-hi,0); q.append(p+min(inner+.10*o,.0031 if abs(p)<.17 else .009))
        q=np.array(q); q=-.38+(q+.38)*(.76/(q[-1]+.38)); q[0],q[-1]=-.38,.38; return q
    ax,ay=axis(-.119,-.053),axis(.065,.131); n,n2=len(ax),len(ay); X,Y=np.meshgrid(ax,ay,indexing='ij'); T=np.load(WORK+'/hero_T.npy'); N=T.shape[0]
    fx=np.clip((X/S+.5)*N-.5,0,N-1.001); fy=np.clip((Y/S+.5)*N-.5,0,N-1.001); i,j=fx.astype(int),fy.astype(int); u,v=fx-i,fy-j
    Z=(T[j,i]*(1-u)*(1-v)+T[j,i+1]*u*(1-v)+T[j+1,i]*(1-u)*v+T[j+1,i+1]*u*v)*M
    Xw,Yw=rr_warp(X,Y); d=np.maximum(np.abs(X),np.abs(Y)); Z=Z-np.where(d>.3795,.0012,0)
    vtx=np.stack([Xw,Yw,Z],-1).reshape(-1,3); uv=np.stack([X/S+.5,Y/S+.5],-1).reshape(-1,2)
    f=grid_faces(n,n2); return mesh(name,vtx,f,mats,uv=uv)
def top_mat():
    """old laminate under thin dust. Colour, dust opacity, roughness and wetness are baked by dust_maps.py (judge them with film_view.py). No bump: at this distance it reads as felt."""
    m=Mat('TABLE_hero_top'); lam=m.img(TEX+'/hero_col.png'); mk=m.n('SeparateColor'); m.L.new(m.img(TEX+'/hero_rs.png',data=True,interp='Linear'),mk.inputs[0]); rough,cover,wet=[m.v(mk.outputs[k]) for k in range(3)]
    wc=m.mix(wet*wet*.9,(.150,.078,.038,1),(.040,.017,.008,1)); col=m.mix(wet.ss(.08,.30),lam,wc); w2=wet.ss(.15,.5); rough=rough*(1-w2)+w2*.05
    b=m.bsdf(Base_Color=col,Roughness=rough,IOR=1.5); m.set(b.inputs['Specular IOR Level'],.62-cover*.40)
    m.set(b.inputs['Sheen Weight'],cover*.08); b.inputs['Sheen Roughness'].default_value=.6; m.set(b.inputs['Diffuse Roughness'],cover*.8)
    return m.done(b)
HAIRS=((-128,18,38,.3,.9,.036),(-62,-118,27,2.1,-1.3,.034),(-168,92,17,1.2,2.2,.050))      # x, y (mm), length, heading, total bend, radius: two hairs and one textile fibre
def lint(name,mat,n=130,seed=3):
    """what lies on the thin dust: three hairs, a few very short fibres, fine crumbs. Real geometry, one mesh"""
    r=np.random.default_rng(seed); T=np.load(WORK+'/hero_T.npy'); W=np.load(WORK+'/hero_wipe.npy'); N=T.shape[0]; ix=lambda q:np.clip(((q/760+.5)*N).astype(int),0,N-1); parts=[]; s=np.linspace(0,1,9)
    c=r.uniform(-335,335,(n,2)); c=c[(W[ix(c[:,1]),ix(c[:,0])]<.08)&(np.hypot(c[:,0],c[:,1])>33)]; k=len(c); L=r.lognormal(np.log(1.1),.5,k).clip(.4,3.2); a=r.uniform(0,6.283,k); ang=a[:,None]+r.normal(0,1.3,(k,1))*s+np.cumsum(r.normal(0,.12,(k,9)),1)
    x=c[:,:1]+np.cumsum(np.cos(ang),1)*L[:,None]/9; y=c[:,1:]+np.cumsum(np.sin(ang),1)*L[:,None]/9; z=T[ix(y),ix(x)]+.02+r.exponential(.07,k)[:,None]*np.sin(np.pi*s); v,f=tubes(np.stack([x,y,z],-1),(r.uniform(.014,.028,k)[:,None]*np.ones(9)),3); parts.append((v,f))
    for hx,hy,Lh,a0,bend,rad in HAIRS:
        q=np.linspace(0,1,60); an=a0+bend*q+.35*np.sin(q*7+hx)*q; px=hx+np.cumsum(np.cos(an))*Lh/60; py=hy+np.cumsum(np.sin(an))*Lh/60; pz=T[ix(py),ix(px)]+rad+.05+.55*np.sin(np.pi*q)**2*(.5+.5*np.sin(q*9+hy)); v,f=tubes(np.stack([px,py,pz],-1)[None],np.full((1,60),rad),5); parts.append((v,f))
    cr=np.concatenate([r.normal((-138,140),(8,12),(4,2)),r.uniform(-340,340,(90,2))]); cr=cr[(np.hypot(cr[:,0],cr[:,1])>33)&((W[ix(cr[:,1]),ix(cr[:,0])]<.3)|(r.random(len(cr))<.25))]
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); iv=np.array([q.co[:] for q in bm.verts]); bm.verts.index_update(); fi=np.array([[q.index for q in p.verts] for p in bm.faces]); bm.free()
    for q in cr:
        s0=min(r.lognormal(np.log(.12),.45),.3); vv=iv*(1+r.normal(0,.22,(len(iv),1)))*s0*np.array([r.uniform(.7,1.8),r.uniform(.7,1.3),.7]); an=r.uniform(0,6.28); R=np.array([[np.cos(an),-np.sin(an),0],[np.sin(an),np.cos(an),0],[0,0,1]]); parts.append((vv@R.T+np.array([q[0],q[1],T[ix(q[1:2]),ix(q[0:1])][0]+s0*.4]),fi))
    v,f=join(parts); return mesh(name,v*M,f,[mat])
def lint_mat():
    m=Mat('TABLE_lint'); n=m.noise(55,2); b=m.bsdf(Base_Color=m.mix(n.ss(.35,.65),(.62,.59,.54,1),(.12,.10,.09,1)),Roughness=.8); return m.done(b)
def edge_mat():
    m=Mat('TABLE_tmould'); X,Y,Z=m.xyz(); n=m.noise(30,4,.6); s=m.noise(700,2,.6); up=m.v(m.xyz(m.n('NewGeometry').outputs['Normal'])[2].k)
    c=m.mix(n.ss(.5,.7)*.5,lin('2F7371'),lin('5D8E86')); d=(up.ss(.05,.8)*.9+n*.18+(s-.5)*.3).clip(); d=d*.45; c=m.mix(d,c,(.20,.20,.195,1))
    return m.done(m.bsdf(Base_Color=c,Roughness=.42+d*.5,Normal=m.bump(s,.0002,.3)))
def tmould(name,mat,z0=-.030):
    """vinyl edge band with three grooves, following the rounded square"""
    h=S/2; r=.045; pts=[]
    for cx,cy,a0 in ((h-r,h-r,0),(-(h-r),h-r,90),(-(h-r),-(h-r),180),(h-r,-(h-r),270)):
        for k in range(13): a=np.radians(a0+k*7.5); pts.append((cx+r*np.cos(a),cy+r*np.sin(a),np.cos(a),np.sin(a)))
    P=np.array(pts); prof=round_prof([(-.0035,-.0002),(-.0008,.0010),(.0028,-.0012),(.0034,-.0075),(.0022,-.0088),(.0036,-.0101),(.0036,-.0188),(.0022,-.0201),(.0034,-.0214),(.0028,-.0288),(-.002,-.0305)],.0012,3)
    v=np.stack([P[:,0:1]+P[:,2:3]*prof[None,:,0],P[:,1:2]+P[:,3:4]*prof[None,:,0],np.broadcast_to(prof[None,:,1],(len(P),len(prof)))],-1).reshape(-1,3); return mesh(name,v,grid_faces(len(P),len(prof),True),[mat])
def ripple(o,times):
    """each dying bank: one fine ring from the paper wall in to the centre and out again. Analytic, any frame alone."""
    nt=bpy.data.node_groups.new('TABLE_ripple','GeometryNodeTree'); nt.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); nt.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=nt.nodes; L=nt.links; gi,go=N.new('NodeGroupInput'),N.new('NodeGroupOutput'); p=N.new('GeometryNodeInputPosition'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(p.outputs[0],sx.inputs[0]); x,y=V(nt,sx.outputs[0]),V(nt,sx.outputs[1]); st=N.new('GeometryNodeInputSceneTime'); t=V(nt,st.outputs['Frame'])/24.0-1/24
    cx,cy=.0045*g.LEVEL*M,-.003*g.LEVEL*M; dx,dy=x-cx,y-cy; r=(dx*dx+dy*dy).sqrt()*1000; Rw=float(g.rinner(g.LEVEL)); v=88.0; tot=0
    # slightly off centre focus so it is not a compass drawing
    ox=(dx*1000-1.8); oy=(dy*1000+1.1); r2=(ox*ox+oy*oy).sqrt()
    for i,t0 in enumerate(times):
        amp=.030*(.55+.45*(i+1)/len(times)); u=(t-t0).max(0.0).min(3.0); on=u.gt(0.0)*u.lt(1.45); s=u*v; q=r2-(Rw-s).abs(); foc=1/(r2*.10+.55).sqrt(); w=1.9
        env=(-(q*q)/(w*w)).exp()*(q*1.55).cos()*(-(u*2.1)).exp()*foc; tot=env*on*amp+tot
    hush=(Rw-r).ss(0,2.2); z=tot*hush*M
    cm=N.new('ShaderNodeCombineXYZ'); L.new(z.k,cm.inputs[2]); sp=N.new('GeometryNodeSetPosition'); L.new(gi.outputs[0],sp.inputs['Geometry']); L.new(cm.outputs[0],sp.inputs['Offset']); L.new(sp.outputs[0],go.inputs[0]); md=o.modifiers.new('ripple','NODES'); md.node_group=nt
def cup_hero(col,parent):
    ms=paper_mats('hero'); a=obj('TABLE_cup',cup_mesh('TABLE_cup',ms),col,parent=parent)
    bub=bubbles(); v,f,ed,th=coffee_data(bub); cm=mesh('TABLE_coffee',v,f,[coffee_mat()],attrs={'wall_mm':ed,'thin':th}); c=obj('TABLE_coffee',cm,col,loc=(0,0,g.LEVEL*M),parent=parent); ripple(c,ring_events())
    v,f=bubble_mesh(bub); obj('TABLE_bubbles',mesh('TABLE_bubbles',v,f,[bubble_mat()]),col,loc=(0,0,g.LEVEL*M),parent=parent)
    v,f=drip_data(); obj('TABLE_drip',mesh('TABLE_drip',v,f,[liquid_mat()]),col,parent=parent); return a
def pendant(col):
    """spun steel dome, teal enamel outside, white inside, dust on its shoulders, frosted bulb a finger below the lip"""
    B=np.array(ct.PENDANT); lip=.012
    m=Mat('TABLE_pend_out'); up=m.v(m.xyz(m.n('NewGeometry').outputs['Normal'])[2].k); n=m.noise(28,4,.6); s=m.noise(420,3,.6); chip=(m.noise(75,4,.65)).ss(.70,.72); d=(up.ss(.15,.75)*(.75+n*.5)+(s-.5)*.35*up.ss(.0,.4)).clip()
    c=m.mix(n*.5,lin('1F6365'),lin('2E7A78')); c=m.mix(chip,c,lin('3A2A20')); c=m.mix(d,c,(.290,.276,.250,1)); mo=m.done(m.bsdf(Base_Color=c,Roughness=.22+d*.7+chip*.4,Normal=m.bump(s*.5-chip*1.0,.0003,.4)))
    m=Mat('TABLE_pend_in'); n=m.noise(16,3,.6); mi=m.done(m.bsdf(Base_Color=m.mix(n.ss(.4,.75)*.5,lin('E9E1CE'),lin('B79F74')),Roughness=.38))
    pr=round_prof([(.021,.150),(.030,.146),(.034,.118),(.075,.106),(.135,.066),(.166,.018),(.170,-.004),(.1735,-.0065),(.1735,-.0095),(.1695,-.0085)],.018,5)*np.array([1,1.0]); v1,f1=lathe(pr,96)
    pi=round_prof([(.1695,-.0085),(.1665,.002),(.1625,.018),(.132,.063),(.073,.103),(.030,.112),(.001,.113)],.018,5); v2,f2=lathe(pi,96)
    z=B[2]+lip
    obj('TABLE_pend_shade',mesh('TABLE_pend_shade',np.concatenate([v1,v2]),np.concatenate([f1,f2+len(v1)]),[mo,mi],mi=np.concatenate([np.zeros(len(f1)),np.ones(len(f2))])),col,loc=(B[0],B[1],z),rot=(.012,-.018,0))
    # bulb: opal glass that glows, hotter in the middle, brass screw collar, porcelain holder
    a=np.radians(np.linspace(-90,58,26)); R=.030; pb=[(max(R*np.cos(q),.0002),R*np.sin(q)) for q in a]; pb+=[(.0140,.040),(.0132,.050),(.0130,.060)]; v,f=lathe(np.array(pb),48)
    m=Mat('TABLE_bulb'); lw=m.n('LayerWeight'); lw.inputs[0].default_value=.5; fc=1-m.v(lw.outputs[1]); em=m.n('Emission'); bb=m.n('Blackbody'); bb.inputs[0].default_value=2650; m.L.new(bb.outputs[0],em.inputs[0]); lit=ct.lit_node(m.nt); X,Y,Z=m.xyz(); nz=m.noise(60,3,.6); dust=1-(Z.ss(-.012,.03))*.55*(.6+nz*.7)
    m.set(em.inputs[1],m.v(lit.outputs['Fac'])*(fc*fc*fc*.8+.2)*dust*(60.0*KPEND)); mb=m.done(em)
    o=obj('TABLE_bulb',mesh('TABLE_bulb',v,f,[mb]),col,loc=(B[0],B[1],B[2]),rot=(.012,-.018,0)); ct.tag_lamp(o,'ALWAYS','bulb',1.0); o.visible_shadow=False
    br=Mat('TABLE_brass_dull'); mbr=br.done(br.bsdf(Base_Color=lin('8E7340'),Metallic=1.0,Roughness=.42)); v,f=lathe(round_prof([(.0145,.050),(.0165,.052),(.0165,.085),(.0225,.088),(.0225,.112)],.002,3),40); obj('TABLE_pend_socket',mesh('TABLE_pend_socket',v,f,[mbr]),col,loc=(B[0],B[1],B[2]),rot=(.012,-.018,0))
    # cord with a loose turn of tape, up to the roof steel
    zt=11.2; k=np.linspace(0,1,60); path=np.stack([B[0]+.006*np.sin(k*5)-.018*(1-k)*0,B[1]+.005*np.sin(k*4+1),z+.150+(zt-z-.150)*k],-1); bk=Mat('TABLE_cord'); mc=bk.done(bk.bsdf(Base_Color=bk.mix(bk.noise(40,3).ss(.4,.7)*.6,(.02,.018,.016,1),(.2,.18,.15,1)),Roughness=.8)); v,f=tubes(path[None],.0036,8); obj('TABLE_pend_cord',mesh('TABLE_pend_cord',v,f,[mc]),col)
KPEND=1.0
def column_base(col,parent,mats):
    """cast four-toe foot, black, chrome column, spider plate under the top"""
    z=-(ct.TABLE[2]-ct.Z1); parts=[]
    chrome,iron=mats
    v,f=lathe(round_prof([(.0375,-.034),(.0375,z+.075),(.050,z+.070),(.052,z+.060)],.004,3),40); obj('TABLE_hero_column',mesh('TABLE_hero_column',v,f,[chrome]),col,parent=parent)
    toes=[]
    for k in range(4):
        a=np.pi/4+k*np.pi/2; s=np.linspace(0,1,14); L=.03+s*.30; zz=z+.052-.030*s**1.6; w=.034-.012*s; hh=.024-.010*s; q=np.linspace(0,2*np.pi,16,endpoint=False)
        P=np.stack([np.broadcast_to(L[:,None],(14,16)),w[:,None]*np.sign(np.cos(q))*np.abs(np.cos(q))**.5,zz[:,None]+hh[:,None]*np.sign(np.sin(q))*np.abs(np.sin(q))**.6],-1).reshape(-1,3); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); f=grid_faces(14,16).copy();
        ff=np.stack([np.array([i*16+j,(i+1)*16+j,(i+1)*16+(j+1)%16,i*16+(j+1)%16]) for i in range(13) for j in range(16)]); v2,f2=lathe(np.array([(.0005,0),(.017,0),(.018,.004),(.018,.012),(.0005,.013)]),16); toes.append((P@R.T,ff)); toes.append((v2+np.array([.315*np.cos(a),.315*np.sin(a),z]),f2))
        toes.append((np.concatenate([P[-16:]@R.T,[[.332*np.cos(a),.332*np.sin(a),z+.022]]]),np.array([[j,(j+1)%16,16] for j in range(16)])))
    v,f=lathe(round_prof([(.001,z+.080),(.045,z+.080),(.062,z+.066),(.066,z+.035)],.006,3),40); toes.append((v,f))
    v,f=join(toes); obj('TABLE_hero_foot',mesh('TABLE_hero_foot',v,f,[iron]),col,parent=parent)
    v,f=join([xf(rbox(.40,.045,.004,.001),(0,0,-.034),(0,0,np.pi/4)),xf(rbox(.40,.045,.004,.001),(0,0,-.0345),(0,0,-np.pi/4)),xf(rbox(S-.012,S-.012,.026,.02,3),(0,0,-.0165))]); obj('TABLE_hero_under',mesh('TABLE_hero_under',v,f,[iron]),col,parent=parent)
def metal_mats():
    m=Mat('TABLE_chrome'); n=m.noise(45,4,.65); p=m.noise(520,3,.6); X,Y,Z=m.xyz(m.n('NewGeometry').outputs['Position']); low=1-(Z-ct.Z1).ss(.0,.35); r=(n*.55+p*.5+low*.13).ss(.60,.68); up=m.v(m.xyz(m.n('NewGeometry').outputs['Normal'])[2].k); d=(up.ss(.25,.9)*.8+m.noise(130,3)*.18).clip()
    c=m.mix(r,(.62,.62,.62,1),m.mix(p,(.12,.045,.018,1),(.26,.11,.045,1))); c=m.mix(d,c,(.290,.276,.250,1)); ch=m.done(m.bsdf(Base_Color=c,Metallic=((1-r)*(1-d)).clip(),Roughness=.16+n*.16+r*.55+d*.6,Normal=m.bump(p*r,.0006,.6)))
    m=Mat('TABLE_iron'); n=m.noise(60,3,.6); up=m.v(m.xyz(m.n('NewGeometry').outputs['Normal'])[2].k); d=(up.ss(.15,.9)*.95+n*.15).clip(); ir=m.done(m.bsdf(Base_Color=m.mix(d,(.022,.021,.020,1),(.290,.276,.250,1)),Roughness=.5+d*.4,Normal=m.bump(m.noise(800,2),.0002,.5)))
    return ch,ir
def flakes(name,seed=11):
    """ceiling paint that came down over the years: thin curled chips, most half sunk in the dust, a few new and white. mm"""
    r=np.random.default_rng(seed); T=np.load(WORK+'/hero_T.npy'); W=np.load(WORK+'/hero_wipe.npy'); N=T.shape[0]; ix=lambda q:int(np.clip((q/760+.5)*N,0,N-1)); parts=[]; n=0
    while n<6:
        p=r.normal(0,(150,150)) if n%3 else r.uniform(-330,330,2)
        if np.abs(p).max()>350 or np.hypot(*p)<48 or W[ix(p[1]),ix(p[0])]>.05 or abs(np.hypot(p[0]+86,p[1]-98)-27.3)<9: continue
        s=float(np.clip(r.lognormal(np.log(1.7),.55),.7,5.2)); k=r.integers(6,10); a=np.sort(r.uniform(0,6.283,k)+0); rr=s*r.uniform(.55,1.15,k); P=np.stack([rr*np.cos(a),rr*np.sin(a)*r.uniform(.55,1)],1); q=[P*f for f in (1,.55)]+[P[:1]*0]; V2=np.concatenate(q); curl=r.uniform(.02,.09); ax=r.uniform(0,6.28); u=V2@np.array([np.cos(ax),np.sin(ax)]); z=curl*u*u+V2@r.normal(0,.05,2); z-=z.min()
        h=r.uniform(.18,.34); top=np.c_[V2,z+h]; bot=np.c_[V2,z]; m=len(V2); f=[]
        for j in range(k):
            i=(j+1)%k; f+=[(j,i,k+i),(j,k+i,k+j),(k+j,k+i,2*k)]; f+=[(m+j,m+k+i,m+i),(m+j,m+k+j,m+k+i),(m+k+j,m+2*k,m+k+i)]; f+=[(j,m+j,m+i),(j,m+i,i)]
        sink=r.uniform(-.06,.03); parts.append((np.concatenate([top,bot])+np.array([p[0],p[1],T[ix(p[1]),ix(p[0])]+sink]),np.array(f))); n+=1
    v,f=join(parts); m=Mat('TABLE_flake'); g_=m.noise(700,3,.6); up=m.v(m.xyz(m.n('NewGeometry').outputs['Normal'])[2].k); rn=m.noise(24,1); d=(up.ss(.2,.9)*(g_*.9+rn*.9-.25)).clip(); mt=m.done(m.bsdf(Base_Color=m.mix(d,(.50,.485,.45,1),(.185,.182,.176,1)),Roughness=.75,Normal=m.bump(g_,.0002,.5))); return mesh(name,v*M,f,[mt],smooth=False)

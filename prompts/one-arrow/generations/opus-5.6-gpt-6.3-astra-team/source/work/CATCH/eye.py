"""publish/CATCH_EYE.blend: macro eye. Collections CATCH_EYE.  Eye space: mm, x to the outer corner, -y forward, z up, origin = ball centre."""
import sys; sys.path.insert(0,'core'); sys.path.insert(0,'work/CATCH'); from common import *; import numpy as np, armour_kit as K
from mathutils.bvhtree import BVHTree
NT=K.NT; reset(); rng=np.random.default_rng(4); EC=np.array([.0270,-.1318,1.6355])
b=append_collection('publish/BODY.blend','BODY'); body=next(o for o in b.all_objects if o.name.startswith('BODY_mesh')); bv=[tuple(v.co) for v in body.data.vertices]; bvh=BVHTree.FromPolygons(bv,[tuple(p.vertices) for p in body.data.polygons])
def face_y(x,z,sd):
    """skin of the face in eye space (mm)"""
    o=np.empty(len(x))
    for i in range(len(x)):
        h=bvh.ray_cast(Vector((sd*(x[i]*1e-3+EC[0]),-.4,z[i]*1e-3+EC[2])),Vector((0,1,0))); o[i]=((h[0].y if h[0] else -.10)-EC[1])*1e3
    return o
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
smax=lambda a,b,k:.5*(a+b+np.sqrt((a-b)**2+k*k))
RB=12.05; N=288
CS=[-.12,.0,.2,.4,.6,.8,1.0]          # lid closure of the shape keys (0 = relaxed open, base)
XI,XO=-14.6,13.4
th=np.arange(N)/N*2*np.pi; up=th<np.pi; u=np.where(up,th/np.pi,2-th/np.pi); qx=.5-.5*np.cos(np.pi*(u*.86+.07)); qx=(qx-qx.min())/(qx.max()-qx.min()); X0=XI+(XO-XI)*qx; Q=2*qx-1
zb=-1.7+2.6*qx
wob=.10*np.sin(X0*1.1+.5)+.07*np.sin(X0*2.3+2)
def margin(c):
    su=np.maximum(1-np.abs((Q+.10)/(1+.10*np.sign(Q+.10)))**2.2,0)**.92; sl=np.maximum(1-np.abs((Q-.16)/(1-.16*np.sign(Q-.16)))**2.5,0)**.95
    zu=zb+6.3*su; zl=zb-5.3*sl; zc=zb-3.3*sl*.95
    cl=.28*np.clip(c,0,1); zu=zu+(zc-zu)*c; zl=zl+(zc-.05-zl)*np.clip(c,0,1)**1.3*.92 if c>0 else zl
    z=np.where(up,zu+wob*.6*(1-abs(c)),zl+wob); return z
def ylid(x,z,h):
    r2=x*x+z*z; s=np.sqrt(np.maximum((RB+h)**2-r2,.01)); pl=np.interp(x,[-16,-12,-4,6,11,15],[6.6,7.0,7.6,6.8,5.6,3.4])+h*.9; return -smax(s,pl,1.4)
def crease():
    sh=np.maximum(1-np.abs(Q)**2.6,0)**.8; return X0*1.09,np.where(up,zb+1.0+9.0*sh,zb-1.0-8.6*sh)
def outer():
    a=np.where(up,np.pi-np.pi*u,np.pi+np.pi*u); return 27*np.cos(a)-0.5,np.where(up,19,21)*np.sin(a)*1.+.5
def smooth_ring(P,n):
    for _ in range(n): P=.5*P+.25*(np.roll(P,1,0)+np.roll(P,-1,0))
    return P
def lids(c,sd,FY):
    xm,zm=X0,margin(c); cx,cz=crease(); ox,oz=outer(); L=[]; H=[]
    # tucked behind the lid, then the wet margin, then the skin
    dx,dz=cx-xm,cz-zm; dl=np.hypot(dx,dz)+1e-6; ex,ez=dx/dl,dz/dl
    tk=np.minimum(1.,dl/3.)
    for s,h in ((3.0,.12),(1.2,.10),(.25,.12),(.02,.32),(-.02,.75),(.02,1.25),(.14,1.62),(.42,1.86)): L.append((xm+ex*s*tk,zm+ez*s*tk,h)); H.append(0)
    nl=18
    for i in range(nl):
        t=(i+1)/nl; s=.42*tk; x=xm+ex*s+(dx-ex*s)*t; z=zm+ez*s+(dz-ez*s)*t
        g=np.exp(-((t-1.)/.10)**2); h=2.0+.5*np.sin(np.pi*min(t*1.15,1))*1.-1.0*g; L.append((x,z,np.where(up,h,h-.35*np.sin(np.pi*t)))); H.append(t)
    R=[np.stack([x,ylid(x,z,h),z],1) for x,z,h in L]
    no=22; cr=R[-1]
    for i in range(no):
        t=(i+1)/no; x=cx+(ox-cx)*t; z=cz+(oz-cz)*t; fo=np.where(up,2.3,1.0)*np.sin(np.pi*np.clip(t*3.2,0,1))*(1-sst(.1,.7,t)); y0=ylid(x,z,1.0+fo); k=sst(.05,.75,t); R.append(np.stack([x,y0*(1-k)+FY[i]*k,z],1)); H.append(1+t)
    R=[smooth_ring(r,2) for r in R]; return np.stack(R),np.array(H)
def mk(name,v,f,mats,col,attrs={},sd=1,world=True,smooth=True,uv=None):
    v=np.asarray(v,float).reshape(-1,3)*1e-3; v=v*[sd,1,1]; f=np.asarray(f)
    if sd<0: f=f[:,::-1]
    me=bpy.data.meshes.new(name); me.from_pydata([],[],[]); me.vertices.add(len(v)); me.vertices.foreach_set('co',(v+EC*[sd,1,1]).astype('f').ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype('i').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype='i')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    for k,d in attrs.items():
        d=np.asarray(d,'f'); 
        if d.ndim==2: a=me.attributes.new(k,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',d.ravel())
        else: a=me.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set('value',d.ravel())
    for m in mats: me.materials.append(m)
    o=bpy.data.objects.new(name,me); col.objects.link(o); o['bone']='head'; o['pivot']=[float(q) for q in EC*[sd,1,1]]; return o
def keys(o,VS,sd):
    o.shape_key_add(name='Basis')
    for j,v in enumerate(VS):
        if CS[j]==0: continue
        kb=o.shape_key_add(name=f'c{j}'); kb.slider_min=-2; kb.data.foreach_set('co',(np.asarray(v,float).reshape(-1,3)*1e-3*[sd,1,1]+EC*[sd,1,1]).astype('f').ravel())
def ringf(m,n,close=True):
    i=np.arange(m*n).reshape(m,n); j=np.roll(i,-1,1) if close else i[:,1:]; i=i if close else i[:,:-1]; return np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4)
# ------------------------------------------------------------------ materials
def principled(k,**a): return k.out(**a)
def skin():
    m=bpy.data.materials.new('CATCH_lid_skin'); k=NT(m); co=k.attr('eco',True); t=k.attr('t')
    n0=k.noise(co,.12,3,.5); n1=k.noise(co,.38,4,.6); n2=k.noise(co,1.9,5,.62); n3=k.noise(co,8.5,3,.6)
    st=k.n('ShaderNodeMapping'); k.set(st.inputs['Vector'],co); st.inputs['Scale'].default_value=(.22,.35,1.5); st.inputs['Rotation'].default_value=(0,.10,0); fold=k.noise(st.outputs[0],1.0,5,.6,.5); fine=k.noise(st.outputs[0],3.4,4,.6,.4)
    lines=k.ss(k.m('ABSOLUTE',k.m('SUBTRACT',fold,.5)),.0,.040); l2=k.ss(k.m('ABSOLUTE',k.m('SUBTRACT',fine,.5)),.0,.05); pore=k.ss(n3,.36,.50)
    c=k.mix(k.ss(n1,.3,.7),(.205,.118,.084),(.128,.068,.049)); c=k.mix(k.m('MULTIPLY',k.m('SUBTRACT',1.,lines),.32),c,(.030,.014,.011)); c=k.mix(k.m('MULTIPLY',k.m('SUBTRACT',1.,pore),.25),c,(.045,.022,.016)); mar=k.ss(t,.045,.0); c=k.mix(k.m('MULTIPLY',mar,.6),c,(.17,.058,.044))
    red=k.m('MULTIPLY',k.ss(t,.5,.05),k.ss(n0,.35,.65)); c=k.mix(k.m('MULTIPLY',red,.35),c,(.14,.040,.030))
    soot=k.ss(k.m('ADD',k.m('ADD',n0,k.m('MULTIPLY',n2,.35)),k.m('MULTIPLY',t,.16)),.66,1.05); c=k.mix(k.m('MULTIPLY',soot,.85),c,(.014,.011,.010))
    fr=k.m('MULTIPLY',k.ss(n3,.56,.66),k.ss(k.m('ADD',k.m('MULTIPLY',n2,.8),k.m('MULTIPLY',k.m('SUBTRACT',t,.4),.22)),.46,.70)); c=k.mix(k.m('MULTIPLY',fr,.10),c,(.40,.44,.48))
    xe=k.n('ShaderNodeSeparateXYZ'); k.set(xe.inputs[0],k.attr('eco',True)); inn=k.ss(xe.outputs[0],30.5,25.5); c=k.mix(k.m('MULTIPLY',k.ss(k.m('ADD',t,k.m('MULTIPLY',k.m('SUBTRACT',n1,.5),.12)),.13,.42,0,.94),k.f(inn,1.,.62)),c,k.mix(inn,k.mix(n1,(.0105,.0078,.0070),(.030,.020,.0165)),k.mix(n1,(.038,.020,.0155),(.070,.036,.028))))      # soot and lamp black round the eye: no face behind the mask
    ld=k.m('MULTIPLY',k.ss(t,.012,.05),k.ss(t,.34,.22)); wv=k.m('ADD',k.m('MULTIPLY',t,62.),k.m('ADD',k.m('MULTIPLY',k.m('SUBTRACT',n1,.5),7.),k.m('MULTIPLY',k.m('SUBTRACT',n0,.5),6.))); fo=k.ss(k.m('ABSOLUTE',k.m('SINE',wv)),.0,.30); fo=k.f(ld,1.,fo); c=k.mix(k.m('MULTIPLY',k.m('SUBTRACT',1.,fo),.55),c,(.028,.013,.010))      # fine folds across the lid
    b0=k.bump(k.m('ADD',lines,k.m('MULTIPLY',fo,2.0)),.00022,.8); b1=k.bump(k.m('ADD',k.m('MULTIPLY',l2,.5),k.m('ADD',k.m('MULTIPLY',pore,.35),n2)),.00012,.75,b0)
    k.out(Base_Color=c,Roughness=k.f(mar,k.m('ADD',k.ss(t,.12,.45,.38,.75),k.m('MULTIPLY',n2,.22)),.14),Subsurface_Weight=.30,Subsurface_Radius=(.0020,.0007,.0004),Subsurface_Scale=1.,Specular_IOR_Level=k.ss(t,.05,.35,.42,.16),Coat_Weight=k.m('MULTIPLY',mar,.9),Coat_Roughness=.05,Normal=b1); return m
def sclera():
    m=bpy.data.materials.new('CATCH_sclera'); k=NT(m); co=k.attr('eco',True); a=k.attr('ang'); lat=k.attr('lat')
    w=k.n('ShaderNodeTexNoise'); k.set(w.inputs['Vector'],co); k.set(w.inputs['Scale'],.42); w.inputs['Detail'].default_value=4; wd=k.vm('ADD',co,k.vm('MULTIPLY',k.vm('SUBTRACT',w.outputs[1],(.5,.5,.5)),(3.4,3.4,3.4)))
    def vein(sc,wi,rnd=1.): v=k.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); k.set(v.inputs['Vector'],wd); k.set(v.inputs['Scale'],sc); k.set(v.inputs['Randomness'],rnd); return k.ss(v.outputs['Distance'],wi,wi*.25)
    n1=k.noise(co,.35,3,.6); n2=k.noise(co,1.4,3,.6); red=k.ss(lat,6.2,11.5)
    v1=k.m('MULTIPLY',vein(.17,.0115),k.ss(k.m('ADD',n1,k.m('MULTIPLY',red,.45)),.42,.72)); v2=k.m('MULTIPLY',vein(.42,.012),k.ss(k.m('ADD',n1,k.m('MULTIPLY',red,.50)),.62,.98)); v3=k.m('MULTIPLY',vein(1.0,.022),k.ss(k.m('ADD',n1,k.m('MULTIPLY',red,.5)),.72,1.1))
    c=k.mix(k.ss(n1,.3,.75),(.330,.285,.258),(.285,.215,.180)); c=k.mix(k.m('MULTIPLY',red,.45),c,(.46,.175,.130)); c=k.mix(k.m('MULTIPLY',v3,.22),c,(.36,.11,.085)); c=k.mix(k.m('MULTIPLY',v2,.42),c,(.32,.060,.044)); c=k.mix(k.m('MULTIPLY',v1,.74),c,(.27,.036,.027))
    sz=k.n('ShaderNodeSeparateXYZ'); k.set(sz.inputs[0],co); c=k.mix(k.ss(sz.outputs[2],50.2,54.6,0,.78),c,(.070,.046,.041)); c=k.mix(k.ss(sz.outputs[2],47.6,44.0,0,.62),c,(.095,.056,.048)); c=k.mix(k.ss(lat,7.2,11.6,0,.55),c,(.120,.066,.054))      # soft shadow under the upper lid
    lim=k.ss(a,.62,.50); c=k.mix(k.m('MULTIPLY',lim,.75),c,(.060,.040,.034))
    k.out(Base_Color=c,Roughness=.5,Specular_IOR_Level=.1,Subsurface_Weight=.28,Subsurface_Radius=(.0022,.0009,.0006),Subsurface_Scale=1.,Normal=k.bump(k.m('ADD',n2,k.m('MULTIPLY',v1,.6)),.00012,.6)); return m
def iris():
    m=bpy.data.materials.new('CATCH_iris'); k=NT(m); p=k.attr('pol',True); t=k.attr('t'); h=k.attr('hgt')
    f1=k.noise(p,1.,5,.62); f2=k.noise(k.vm('MULTIPLY',p,(2.7,.7,2.7)),1.3,4,.65); rad=k.ss(k.m('ADD',k.m('MULTIPLY',f1,.7),k.m('MULTIPLY',h,.45)),.34,.72)
    c=k.mix(rad,(.018,.0070,.0028),(.102,.040,.0132)); c=k.mix(k.m('MULTIPLY',k.ss(f2,.52,.70),.6),c,(.188,.084,.029)); col=k.m('MULTIPLY',k.ss(t,.12,.30),k.ss(t,.52,.34)); c=k.mix(k.m('MULTIPLY',col,.40),c,(.200,.086,.027))
    c=k.mix(k.ss(t,.60,.90),c,(.006,.0036,.0032)); c=k.mix(k.ss(t,.085,.0),c,(.010,.005,.003))
    k.out(Base_Color=c,Roughness=.55,Specular_IOR_Level=.25,Subsurface_Weight=.1,Subsurface_Radius=(.0008,.0004,.0002),Subsurface_Scale=1.,Normal=k.bump(k.m('ADD',f1,k.m('MULTIPLY',f2,.6)),.00022,1.)); return m
def film():
    """tear film and cornea in one: refracts for the camera, lets light through to the iris"""
    m=bpy.data.materials.new('CATCH_film'); m.use_nodes=True; k=NT(m); co=k.attr('eco',True); cor=k.attr('cor'); tv=k.n('ShaderNodeValue'); tv.name='TEAR'; tv.outputs[0].default_value=0.; cz=k.n('ShaderNodeCombineXYZ'); k.set(cz.inputs[2],k.m('MULTIPLY',tv.outputs[0],-3.)); n=k.noise(k.vm('ADD',co,cz.outputs[0]),.7,3,.5); nb=k.bump(n,.00005,k.m('ADD',.35,k.m('MULTIPLY',tv.outputs[0],1.3,clamp=True)))
    t=k.t; nd=t.nodes; [nd.remove(x) for x in list(nd) if x.type in('BSDF_PRINCIPLED','OUTPUT_MATERIAL')]
    N=lambda ty,**a:k.n(ty,**a); fr=N('ShaderNodeFresnel'); fr.inputs[0].default_value=1.40; t.links.new(nb,fr.inputs[1]); gl=N('ShaderNodeBsdfAnisotropic') if hasattr(bpy.types,'ShaderNodeBsdfAnisotropic') else N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.012; gl.inputs['Color'].default_value=(1,1,1,1); t.links.new(nb,gl.inputs['Normal'])
    rf=N('ShaderNodeBsdfRefraction'); rf.inputs['IOR'].default_value=1.336; rf.inputs['Roughness'].default_value=0; tr=N('ShaderNodeBsdfTransparent'); lp=N('ShaderNodeLightPath')
    thru=N('ShaderNodeMixShader'); s=k.m('MULTIPLY',lp.outputs['Is Camera Ray'],cor); k.set(thru.inputs[0],s); t.links.new(tr.outputs[0],thru.inputs[1]); t.links.new(rf.outputs[0],thru.inputs[2])
    mx=N('ShaderNodeMixShader'); k.set(mx.inputs[0],k.m('MULTIPLY',k.m('MINIMUM',k.m('MULTIPLY',fr.outputs[0],1.9,clamp=True),k.f(cor,.14,1.)),lp.outputs['Is Camera Ray'])); t.links.new(thru.outputs[0],mx.inputs[1]); t.links.new(gl.outputs[0],mx.inputs[2]); o=N('ShaderNodeOutputMaterial'); t.links.new(mx.outputs[0],o.inputs[0]); return m
def simple(name,**a): m=bpy.data.materials.new(name); k=NT(m); k.out(**a); return m
SK,SC,IR,FI=skin(),sclera(),iris(),film(); PU=simple('CATCH_pupil',Base_Color=(.0006,.0005,.0005),Roughness=1.,Specular_IOR_Level=0.); LA=simple('CATCH_lash',Base_Color=(.012,.008,.006),Roughness=.38); FRO=simple('CATCH_lash_frost',Base_Color=(.80,.86,.92),Roughness=.32,Subsurface_Weight=.4,Subsurface_Radius=(.0003,.0004,.0005),Subsurface_Scale=1.,Coat_Weight=.5,Coat_Roughness=.1)
TEAR=bpy.data.materials.new('CATCH_tear'); k=NT(TEAR); 
t=k.t; [t.nodes.remove(x) for x in list(t.nodes) if x.type in('BSDF_PRINCIPLED','OUTPUT_MATERIAL')]; fr=k.n('ShaderNodeFresnel'); fr.inputs[0].default_value=1.34; g=k.n('ShaderNodeBsdfGlossy' if hasattr(bpy.types,'ShaderNodeBsdfGlossy') else 'ShaderNodeBsdfAnisotropic'); g.inputs['Roughness'].default_value=.10; tr=k.n('ShaderNodeBsdfTransparent'); mx=k.n('ShaderNodeMixShader'); k.set(mx.inputs[0],k.m('MAXIMUM',k.m('MULTIPLY',fr.outputs[0],3.,clamp=True),.30)); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(g.outputs[0],mx.inputs[2]); o_=k.n('ShaderNodeOutputMaterial'); t.links.new(mx.outputs[0],o_.inputs[0])
CAR=simple('CATCH_caruncle',Base_Color=(.21,.080,.062),Roughness=.36,Subsurface_Weight=.5,Subsurface_Radius=(.002,.0007,.0004),Subsurface_Scale=1.,Coat_Weight=.55,Coat_Roughness=.12)
CON=bpy.data.materials.new('CATCH_conj'); k=NT(CON); co=k.attr('eco',True); xs=k.n('ShaderNodeSeparateXYZ'); k.set(xs.inputs[0],co); q0=k.noise(co,.5,4,.6); q1=k.noise(co,2.2,4,.65); vv=k.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); k.set(vv.inputs['Vector'],k.vm('ADD',co,k.vm('MULTIPLY',k.vm('SUBTRACT',__import__('iron').noisec(k,co,.6),(.5,.5,.5)),(3.,3.,3.)))); k.set(vv.inputs['Scale'],.42)
c_=k.mix(q0,(.26,.115,.092),(.17,.060,.047)); c_=k.mix(k.ss(xs.outputs[0],36.5,41.5),c_,(.30,.185,.155)); c_=k.mix(k.m('MULTIPLY',k.ss(vv.outputs['Distance'],.03,.006),k.ss(q0,.42,.60,0,.6)),c_,(.20,.024,.018))
k.out(Base_Color=c_,Normal=k.bump(k.m('ADD',q0,k.m('MULTIPLY',q1,.5)),.00035,.8),Roughness=.3,Subsurface_Weight=.4,Subsurface_Radius=(.002,.0007,.0004),Subsurface_Scale=1.,Coat_Weight=1.,Coat_Roughness=.06)
col=coll('CATCH_EYE')
for sd,S in ((1,'L'),(-1,'R')):
    cx,cz=crease(); ox,oz=outer(); FY=[]
    for i in range(22): t_=(i+1)/22; FY.append(face_y(cx+(ox-cx)*t_,cz+(oz-cz)*t_,sd)+(1.2 if t_>.9 else 0))
    for i in range(22): FY[i]=smooth_ring(FY[i],3)
    VS=[lids(c,sd,FY)[0] for c in CS]; H=lids(0,sd,FY)[1]; b0=VS[1]; m_,n_=b0.shape[:2]; tt=np.repeat(H[:,None],n_,1).ravel(); lco=np.stack([np.repeat(X0[None]*.35,m_,0).ravel(),tt*7+np.repeat((up*40.)[None],m_,0).ravel(),0*tt],1)
    o=mk(f'CATCH_lids.{S}',b0,ringf(m_,n_),[SK],col,dict(eco=b0.reshape(-1,3)+40,t=tt,lco=lco),sd); keys(o,VS,sd); s=o.modifiers.new('S','SUBSURF'); s.levels=0; s.render_levels=2
    # tear line: lies in the corner between lower lid and ball
    VT=[]; lo=np.where(~up)[0]; lo=lo[6:-6]
    for c in CS:
        z=margin(c)[lo]; x=X0[lo]; y=ylid(x,z,.0); P_=np.stack([x,y-.18,z+.16],1); T=np.gradient(P_,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); A=np.cross(T,[0,0,1.]); A/=np.linalg.norm(A,axis=1,keepdims=True); B=np.cross(T,A); r=.34+.09*np.sin(x*.9+1); VT.append(np.stack([P_+A*(r*np.cos(a))[:,None]+B*(r*np.sin(a))[:,None] for a in np.arange(10)/10*2*np.pi],1))
    o=mk(f'CATCH_tear.{S}',VT[1],ringf(len(lo),10),[TEAR],col,{},sd); keys(o,VT,sd); o.visible_shadow=False
    # lashes
    def lashes(c,seed=7+sd):
        r=np.random.default_rng(seed); z=margin(c); Vv=[]; roots=[]; tips=[]
        for upper,cnt,LL in ((True,92,7.8),(False,54,4.2)):
            idx=np.where(up)[0] if upper else np.where(~up)[0][::-1]; clump=0; 
            for j in range(cnt):
                q=.10+.87*(j+r.uniform(-.35,.35))/cnt; k_=idx[0]+q*(len(idx)-1)*(1 if upper else -1); a=int(np.floor(k_))%N; b_=(a+1)%N; w=k_-np.floor(k_); x=X0[a]*(1-w)+X0[b_]*w; zz=z[a]*(1-w)+z[b_]*w
                row=r.uniform(1.25,1.85); y=float(ylid(np.array([x]),np.array([zz]),np.array([row]))[0]); p=np.array([x,y,zz]); rd=np.array([x*.75,y,zz*.95]); rd/=np.linalg.norm(rd); upv=np.array([0,0,1.])-rd*rd[2]; upv/=np.linalg.norm(upv); s=1 if upper else -1
                if j%3==0: clump=r.normal(0,.22)
                sidev=np.cross(rd,upv); L_=LL*(1-.35*abs(2*q-1.1)**2)*r.uniform(.72,1.12); d=rd*.92+upv*s*(-.10 if upper else .16)+sidev*((q-.5)*-.9*1.+clump+r.normal(0,.10))*(1 if 1 else 0); d/=np.linalg.norm(d); cv=(upv*s*(.62 if upper else .35)+[0,0,-.10])*r.uniform(.6,1.25)
                tq=np.linspace(0,1,8)[:,None]; C_=p+d*L_*tq+cv*L_*.42*tq**2; rad=.058*(1-tq[:,0]**1.6*.88)*(1 if upper else .75)*r.uniform(.8,1.15)
                e1=np.cross(d,cv); e1/=np.linalg.norm(e1); e2=np.cross(d,e1); Vv.append(np.stack([C_+(e1*np.cos(a_)+e2*np.sin(a_))*rad[:,None] for a_ in np.arange(5)/5*2*np.pi],1)); roots.append(C_)
        return np.array(Vv),np.array(roots)
    LS=[lashes(c) for c in CS]; nl=len(LS[1][0]); F=np.concatenate([ringf(8,5)+i*40 for i in range(nl)]); o=mk(f'CATCH_lash.{S}',LS[1][0],F,[LA],col,{},sd); keys(o,[a for a,_ in LS],sd)
    # frost grains on the lashes
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1.); iv=np.array([v.co for v in bm.verts]); if_=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    r=np.random.default_rng(21+sd); G=[]
    for i in range(nl):
        den=int(r.choice([0,10,22,38],p=[.50,.24,.18,.08])); t0=r.uniform(.25,.8); t1=min(1.,t0+r.uniform(.12,.5))
        for _ in range(den): G.append((i,r.uniform(t0,t1),r.normal(0,1,3)*.034,r.uniform(.011,.034)*(1.5 if r.random()<.06 else 1),r.uniform(.45,2.1,3)))
    def fro(R_):
        o_=[]
        for i,t_,off,sz,sc in G: x=t_*7; a=min(int(x),6); p=R_[i][a]*(1-(x-a))+R_[i][a+1]*(x-a)+off; o_.append(iv*sz*sc+p)
        return np.array(o_)
    fb=fro(LS[1][1]); F=np.concatenate([if_+i*len(iv) for i in range(len(G))]); o=mk(f'CATCH_lashfrost.{S}',fb,F,[FRO],col,{},sd); keys(o,[fro(R_) for _,R_ in LS],sd)
    # ---- ball
    A=96; ph=np.arange(A)/A*2*np.pi; a_=np.r_[np.linspace(.495,.62,8),np.linspace(.66,2.1,34)]; T_,P_=np.meshgrid(a_,ph,indexing='ij'); rr=12.0-.35*sst(.60,.49,T_); V_=np.stack([rr*np.sin(T_)*np.cos(P_),-rr*np.cos(T_),rr*np.sin(T_)*np.sin(P_)],-1); v=V_.reshape(-1,3)
    mk(f'CATCH_eye.{S}_sclera',v,ringf(len(a_),A)[:,::-1],[SC],col,dict(eco=v+50,ang=T_.ravel(),lat=np.abs(v[:,0])),sd)
    # iris with real relief; key 'small' = tight pupil
    A=360; ph=np.arange(A)/A*2*np.pi; tr_=np.linspace(0,1,44); T_,P_=np.meshgrid(tr_,ph,indexing='ij'); r=np.random.default_rng(3)
    fib=np.zeros(A); 
    for q in range(3,90): fib+=r.normal()*np.cos(q*ph+r.uniform(0,6.28))/q**.35
    fib/=fib.std(); fib2=np.roll(fib,37); hgt=(fib[None]*(1-tr_[:,None])+fib2[None]*tr_[:,None]); cry=np.zeros_like(hgt)
    for _ in range(26): pa,pt=r.uniform(0,6.28),r.uniform(.28,.72); da=np.angle(np.exp(1j*(ph-pa))); cry-=np.exp(-(da/r.uniform(.05,.12))**2)[None]*np.exp(-((tr_-pt)/r.uniform(.06,.14))**2)[:,None]
    env=(sst(.02,.18,tr_)*sst(1.,.8,tr_))[:,None]; rel=(hgt*.050+cry*.20)*env+(.16*np.exp(-((tr_-.32)/.10)**2)+.10*np.exp(-((tr_-.03)/.03)**2)*(1+.35*np.cos(ph*60)[None].T.T[0].reshape(1,-1)) if 0 else .16*np.exp(-((tr_-.32)/.10)**2))[:,None]
    def irisv(pr): rad=pr+(6.05-pr)*T_; y=-(9.75+.42*(1-T_)**1.2+rel); return np.stack([rad*np.cos(P_),y,rad*np.sin(P_)],-1)
    v0=irisv(2.35); o=mk(f'CATCH_eye.{S}_iris',v0,ringf(44,A)[:,::-1],[IR],col,dict(t=T_.ravel(),hgt=(hgt*.5+cry*.8).ravel(),pol=np.stack([np.cos(P_)*9,T_*1.6,np.sin(P_)*9],-1).reshape(-1,3)),sd); o.shape_key_add(name='Basis'); kb=o.shape_key_add(name='small'); kb.data.foreach_set('co',(irisv(1.25).reshape(-1,3)*1e-3*[sd,1,1]+EC*[sd,1,1]).astype('f').ravel())
    d=np.stack([4.2*np.cos(ph),0*ph-9.0,4.2*np.sin(ph)],1); mk(f'CATCH_eye.{S}_pupil',np.r_[d,[[0,-9.,0]]],np.stack([np.arange(A),np.full(A,A),np.roll(np.arange(A),-1)],1),[PU],col,{},sd)
    A=128; ph=np.arange(A)/A*2*np.pi; a_=np.r_[np.linspace(.002,.62,40),np.linspace(.645,1.9,30)]; T_,P_=np.meshgrid(a_,ph,indexing='ij'); xx=12.08*np.sin(T_); capR=8.26; dome=13.1-capR+np.sqrt(np.maximum(capR**2-(xx)**2,0)); y=np.where(T_<.75,smax(12.08*np.cos(T_),dome,.35),12.08*np.cos(T_)); y=np.where(T_<.75,y-(.35**2/4)/np.maximum(np.abs(12.08*np.cos(T_)-dome),.2)*0,y)
    v=np.stack([xx*np.cos(P_),-y,xx*np.sin(P_)],-1).reshape(-1,3); mk(f'CATCH_eye.{S}_film',v,ringf(len(a_),A)[:,::-1],[FI],col,dict(eco=v+30,cor=sst(.60,.50,T_).ravel()),sd).visible_shadow=False
    a_=np.linspace(.02,1.5,72); A=128; ph=np.arange(A)/A*2*np.pi; T_,P_=np.meshgrid(a_,ph,indexing='ij'); xq=17.0*np.sin(T_)*np.cos(P_)-.6; zq=9.4*np.sin(T_)*np.sin(P_)-.4
    # nose side: the fold (plica) leans on the ball exactly where the lens sees its horizon (x about -8), then runs into the corner; no gap at any gaze because the ball is a sphere there
    Yp=np.interp(xq,[-17.6,-15.5,-14.4,-13.2,-12.,-10.8,-9.8,-9.0,-8.3,-7.6,-6.6,-5.,-2.,0.],[2.5,4.9,5.9,6.7,7.2,7.65,8.1,8.40,8.82,9.18,9.5,9.4,8.6,8.3])+.10*np.sin(zq*1.7+.6)+.07*np.sin(zq*3.9+xq*1.3)+.05*np.sin(xq*5.1+zq*.8); yin=-np.sqrt(np.maximum(Yp**2-np.where(np.abs(zq)<9,zq,9)**2,.5)); yo=-(8.3-3.0*sst(0,9,xq))*np.cos(T_); w_=sst(-4.5,-1.,xq); yy=yin*(1-w_)+yo*w_
    v=np.stack([xq,yy,zq],-1).reshape(-1,3); mk(f'CATCH_conj.{S}',v,ringf(72,A)[:,::-1],[CON],col,dict(eco=v+50),sd)
    # caruncle
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1.); v=np.array([q.co for q in bm.verts]); f=np.array([[q.index for q in x.verts] for x in bm.faces]); bm.free(); v=v*(1+.05*np.sin(v[:,:1]*5+1)*np.cos(v[:,2:]*4+2)+.03*np.sin(v[:,1:2]*8)); v=v*[2.0,1.05,1.25]+[XI+2.2,-6.55,-1.75]; mk(f'CATCH_caruncle.{S}',v,f,[CAR],col,{},sd)
bpy.data.collections.remove(b)
for o in list(bpy.data.objects):
    if not o.users_collection: bpy.data.objects.remove(o)
bpy.data.orphans_purge(do_recursive=True)
for o in col.objects: print(o.name,len(o.data.polygons))
publish('CATCH_EYE')

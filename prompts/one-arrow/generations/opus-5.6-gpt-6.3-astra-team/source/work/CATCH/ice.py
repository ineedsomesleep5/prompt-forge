"""winter on A for the macro: dry materials, fine rime (0.2-1 mm crystals) on mask and hand, frozen drops on the iron, ice in the moustache"""
import sys, os; sys.path.insert(0,'core'); from common import *; import math, numpy as np, armour_kit as K, bmesh
class NX(K.NT):
    def __init__(s,nt): s.t=nt; s.x=0
def rime(mat,amt=.5,mudf=0.,co='rco',cav='cav'):
    if mat.get('rimed'): return
    mat['rimed']=1; nt=mat.node_tree; out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); src=out.inputs[0].links[0].from_socket; k=NX(nt); p=k.attr(co,True); cv=k.attr(cav)
    g=k.n('ShaderNodeNewGeometry'); N=g.outputs['Normal']; sx=k.n('ShaderNodeSeparateXYZ'); k.set(sx.inputs[0],N); nz=sx.outputs[2]; d=k.n('ShaderNodeVectorMath',operation='DOT_PRODUCT'); k.set(d.inputs[0],N); d.inputs[1].default_value=(-.25,-.93,.25); wd=d.outputs['Value']
    big=k.noise(p,42,3,.55); mid=k.noise(p,230,4,.65); fin=k.noise(p,1100,4,.72); xf=k.noise(p,5200,2,.6)
    s=k.m('ADD',k.m('MULTIPLY',k.ss(nz,-.1,.9),.30),k.m('MULTIPLY',k.ss(wd,-.2,1.),.12)); s=k.m('ADD',s,k.m('MULTIPLY',k.m('MINIMUM',cv,.70),.72)); s=k.m('ADD',s,k.m('MULTIPLY',k.m('SUBTRACT',big,.5),.70)); s=k.m('ADD',s,k.m('MULTIPLY',k.m('SUBTRACT',mid,.5),1.30)); s=k.m('ADD',s,k.m('MULTIPLY',k.m('SUBTRACT',fin,.5),.75)); T=1.12-.75*amt
    lay=k.ss(s,T,T+.50); m1=k.m('MULTIPLY',lay,k.ss(k.m('ADD',fin,k.m('MULTIPLY',k.m('SUBTRACT',xf,.5),1.1)),.44,.60,.08,1.))
    gr=k.m('MULTIPLY',k.ss(k.m('ADD',k.noise(p,2300,4,.72,.6),k.m('MULTIPLY',k.m('SUBTRACT',fin,.5),.35)),.63,.69),k.ss(s,T-.55,T+.25))
    vg=k.n('ShaderNodeTexVoronoi'); k.set(vg.inputs['Vector'],p); k.set(vg.inputs['Scale'],2300.); gc=k.n('ShaderNodeSeparateColor'); k.set(gc.inputs[0],vg.outputs['Color']); gran=k.m('MULTIPLY',k.ss(k.m('ADD',gc.outputs[0],k.m('MULTIPLY',lay,.45)),.55,.80),k.ss(vg.outputs['Distance'],.62,.30))      # single crystals, thicker in the middle of a patch
    v2=k.n('ShaderNodeTexVoronoi'); k.set(v2.inputs['Vector'],p); k.set(v2.inputs['Scale'],3600.); m=k.m('MAXIMUM',k.m('MULTIPLY',k.m('MULTIPLY',k.m('MULTIPLY',m1,gran),.60),k.ss(xf,.28,.62,.35,1.)),k.m('MULTIPLY',gr,.55))
    nn=k.vm('NORMALIZE',k.vm('ADD',N,k.vm('MULTIPLY',k.vm('SUBTRACT',v2.outputs['Color'],(.5,.5,.5)),(1.1,1.1,1.1)))); bp=k.bump(k.m('ADD',k.m('MULTIPLY',m1,.6),k.m('ADD',fin,k.m('MULTIPLY',xf,.4))),.00035,.8,nn)
    b=k.n('ShaderNodeBsdfPrincipled'); [k.set(b.inputs[a],q) for a,q in (('Base Color',k.mix(k.ss(mid,.3,.7),(.52,.56,.61),(.36,.40,.45))),('Roughness',.30),('IOR',1.31),('Normal',bp),('Specular IOR Level',.6))]
    mx=k.n('ShaderNodeMixShader'); k.set(mx.inputs[0],m); nt.links.new(src,mx.inputs[1]); nt.links.new(b.outputs[0],mx.inputs[2]); last=mx.outputs[0]
    if mudf:
        mm=k.ss(k.m('ADD',k.m('ADD',k.m('MULTIPLY',cv,.45),k.m('MULTIPLY',k.m('SUBTRACT',mid,.5),1.3)),k.m('MULTIPLY',k.m('SUBTRACT',big,.5),1.3)),.55-.5*mudf,.80-.5*mudf); mm=k.m('MULTIPLY',mm,k.ss(fin,.30,.55,.45,1.)); q=k.n('ShaderNodeBsdfPrincipled'); [k.set(q.inputs[a],x) for a,x in (('Base Color',k.mix(fin,(.040,.030,.022),(.115,.088,.066))),('Roughness',.82),('Normal',k.bump(k.m('ADD',mm,fin),.0004,.8)))]
        my=k.n('ShaderNodeMixShader'); k.set(my.inputs[0],k.m('MULTIPLY',mm,.85)); nt.links.new(src,my.inputs[1]); nt.links.new(q.outputs[0],my.inputs[2]); nt.links.new(my.outputs[0],mx.inputs[1])
    nt.links.new(last,out.inputs[0])
def ice_mat(name='CATCH_ice',white=.25):
    m=bpy.data.materials.new(name); k=K.NT(m); p=k.n('ShaderNodeTexCoord').outputs['Object']; n=k.noise(p,900,3,.6); k.out(Base_Color=(.93,.96,1.),Transmission_Weight=1.-white,Roughness=k.ss(n,.35,.7,.04,.22),IOR=1.31,Normal=k.bump(n,.00015,.6)); return m
def ico(sub=2): bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.); v=np.array([x.co for x in bm.verts]); f=np.array([[x.index for x in q.verts] for q in bm.faces]); bm.free(); return v,f
def blobs(name,L,mat,c,like,sub=2):
    """L = (centre, axes 3x3 rows scaled) in the mesh space of `like`"""
    v,f=ico(sub); V=np.concatenate([v@A+p for p,A in L]); F=np.concatenate([f+i*len(v) for i in range(len(L))]); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F.tolist()); me.shade_smooth(); me.materials.append(mat); o=bpy.data.objects.new(name,me); c.objects.link(o); o.parent=like.parent; o.parent_type=like.parent_type; o.parent_bone=like.parent_bone; o.matrix_parent_inverse=like.matrix_parent_inverse.copy(); o.matrix_basis=like.matrix_basis.copy(); o['part']='MASK'; return o
def drops(c,seed=3):
    r=np.random.default_rng(seed); o=next(x for x in c.objects if x.name.startswith('MASK_A_shell')); me=o.data; n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3).astype(float); no=np.empty(n*3,np.float32); me.vertex_normals.foreach_get('vector',no); no=no.reshape(-1,3).astype(float)
    M=np.array(o.matrix_basis)[:3,:3]; print('MASK box',co.min(0),co.max(0)); E=np.array([.034,-.1395,1.6355]); d=np.linalg.norm(co-E,axis=1); outw=(no*(co-np.array([0,-.04,1.62]))).sum(1)>.02
    w=np.where(outw&(no[:,2]<.25)&(no[:,2]>-.92),1.,0.)*(np.exp(-(d/.035)**2)+.10); w[d<.017]=0; w/=w.sum(); ix=r.choice(n,260,p=w); keep=[]; [keep.append(i) for i in ix if all(np.linalg.norm(co[i]-co[j])>.0032 for j in keep)]; L=[]
    for i in keep[:46]:
        N=no[i]; s=r.uniform(.00025,.00070)*(1.8 if r.random()<.10 else 1); dn=np.array([0,0,-1.])-N*(-N[2]); l=np.linalg.norm(dn)+1e-6; dn/=l; t=np.cross(N,dn); el=r.uniform(1.0,1.7 if l>.5 else 1.15); L.append((co[i]+N*s*.25,np.stack([N*s*.42,dn*s*el,t*s*r.uniform(.8,1.05)]).copy()))
    return blobs('CATCH_ice_drops',[(p,A) for p,A in L],ice_mat(white=.03),c,o)
def beard(c,seed=5):
    """clumps of ice where the breath freezes in the moustache"""
    r=np.random.default_rng(seed); h=next((x for x in c.objects if x.type=='CURVES'),None)
    if not h: return
    cu=h.data; P=np.empty(len(cu.attributes['position'].data)*3,np.float32); cu.attributes['position'].data.foreach_get('vector',P); P=P.reshape(-1,3).astype(float); off=[x.first_point_index for x in cu.curves]+[len(P)]; L=[]; n=len(off)-1; print('HAIR',n,'strands',P.min(0),P.max(0))
    for i in r.choice(n,min(n,420),replace=False):
        q=P[off[i]:off[i+1]]; m=len(q); t=r.uniform(.25,.9); k=int(r.integers(1,6)); s=r.uniform(.00018,.0006)
        for j in range(k):
            x=min(.999,t+j*.022)*(m-1); a=int(x); p=q[a]*(1-(x-a))+q[min(a+1,m-1)]*(x-a); L.append((p+r.normal(0,1,3)*s*.4,np.diag(s*r.uniform(.6,1.5,3))))
    o=blobs('CATCH_ice_beard',L,ice_mat('CATCH_ice_beard',.55),c,h,1); mt=h.data.materials[0]; nt=mt.node_tree; out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'); src=out.inputs[0].links[0].from_socket; k=NX(nt); p=k.n('ShaderNodeTexCoord').outputs['Object']; f=k.m('MULTIPLY',k.ss(k.m('ADD',k.noise(p,55,3,.6),k.m('MULTIPLY',k.noise(p,900,2,.6),.5)),.70,.95),.75); b=k.n('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value=(.52,.57,.62,1); mx=k.n('ShaderNodeMixShader'); k.set(mx.inputs[0],f); nt.links.new(src,mx.inputs[1]); nt.links.new(b.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
def worn(obs):
    """months in the field: the lacquer is blind and cloudy, smoke sits on it, only the lame edges are rubbed"""
    ms={s.material for o in obs for s in o.material_slots if s.material and any(x in s.material.name for x in ('lacquer','KIT_iron','KIT_gold','KATANA_A_LAC'))}
    for m in ms:
        if m.get('worn'): continue
        m['worn']=1; k=NX(m.node_tree); p=k.attr('rco',True); n1=k.noise(p,9,4,.6); n2=k.noise(p,75,5,.68); n3=k.noise(p,900,3,.6); cl=k.m('ADD',k.m('MULTIPLY',k.m('SUBTRACT',n1,.5),.55),k.m('MULTIPLY',k.m('SUBTRACT',n2,.5),.60)); soot=k.ss(k.m('ADD',n1,k.m('MULTIPLY',k.m('SUBTRACT',n2,.5),.8)),.46,.74)
        for b in [n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']:
            I=b.inputs; g=lambda i: i.links[0].from_socket if i.is_linked else (tuple(i.default_value)[:3] if i.type=='RGBA' else i.default_value)
            r0=g(I['Roughness']); k.set(I['Roughness'],k.m('MINIMUM',k.m('ADD',k.m('MAXIMUM',r0,.36),k.m('ADD',cl,k.m('MULTIPLY',n3,.10))),.85)); k.set(I['Coat Weight'],k.m('MULTIPLY',g(I['Coat Weight']),k.f(soot,.45,.10))); k.set(I['Coat Roughness'],k.m('ADD',k.m('MAXIMUM',g(I['Coat Roughness']),.24),k.m('MULTIPLY',cl,.4)))
            c0=g(I['Base Color']); k.set(I['Base Color'],k.mix(k.m('MULTIPLY',soot,.55),c0,k.mix(n2,(.0085,.0078,.0072),(.030,.026,.023))))
def fit(o,flat):
    """lay a clump on the true surface of its plate: rim buried in the iron, crown at flat x its height, then a finer, crumbly skin"""
    from mathutils.bvhtree import BVHTree; from mathutils import noise
    par=o.parent; pv=[v.co.copy() for v in par.data.vertices]; T=BVHTree.FromPolygons(pv,[tuple(p.vertices) for p in par.data.polygons]); up=(o.matrix_world.to_3x3().inverted()@Vector((0,0,1))).normalized()
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    for _ in range(2): bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True); bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    rim={v for v in bm.verts if v.is_boundary}; ring={v:0 for v in rim}; fr=list(rim)
    for d in range(1,7):
        nx_=[]
        for v in fr:
            for e in v.link_edges:
                w=e.other_vert(v)
                if w not in ring: ring[w]=d; nx_.append(w)
        fr=nx_
    new={}
    for v in bm.verts:
        h=T.ray_cast(v.co+up*.03,-up,.08); q=h[0] if h[0] is not None else T.find_nearest(v.co)[0]; t=max(0.,(v.co-q).dot(up)); d=ring.get(v,7); r=math.sqrt(max(0.,1-(1-min(1.,d/6))**2)); n=noise.noise(v.co*160)*.5+noise.noise(v.co*420)*.3
        new[v]=q+up*(-.0012 if d==0 else max(.0012,t*flat)*r*(1+.30*n)+.0002)
    for v,q in new.items(): v.co=q
    bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if v not in rim],factor=.35,use_axis_x=True,use_axis_y=True,use_axis_z=True); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth()
def thin(c,caps,mats,names=('sode','watagami','shoulder'),paint=.05,flat=1.):
    """the painted snow goes; a few real clumps with a thick round edge stay on the shoulder plates, broken open along the ridges"""
    for m in mats:
        for n in (m.node_tree.nodes if m.node_tree else []):
            if n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith('WORLD_FROST'): n.inputs['Snow'].default_value=paint
    keep=[]
    for o in caps:
        par=o.parent.name.lower() if o.parent else ''
        if any(x in par for x in names): keep.append(o.name)
        else: bpy.data.objects.remove(o)
    if keep:
        sm=bpy.data.materials['WORLD_snowcap'].copy(); sm.name='CATCH_snowcap_'+names[0]; b=next(n for n in sm.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); k=NX(sm.node_tree); src=b.inputs['Base Color'].links[0].from_socket; k.set(b.inputs['Base Color'],k.mix(.42,src,(.30,.32,.35)))      # dusk: old snow, sooty
        for nm in keep: o=bpy.data.objects[nm]; o.data.materials.clear(); o.data.materials.append(sm); o['part']=o.parent.get('part')
        bpy.context.view_layer.update()
        for nm in keep: fit(bpy.data.objects[nm],flat)
    print('SNOW caps kept',[(n,len(bpy.data.objects[n].data.polygons),[round(x*100,1) for x in bpy.data.objects[n].dimensions]) for n in keep])
def winter(c):
    for o in list(c.objects):
        if o.name.startswith(('SLEEVES_A_links','SLEEVES_A_mail.L','SLEEVES_A_stitch.L')): bpy.data.objects.remove(o)
    sys.path.insert(0,'work/POSE'); import look_soldier as LS, frost
    ms={s.material for o in c.all_objects for s in getattr(o,'material_slots',[]) if s.material}
    for m in ms:
        if m.name.startswith('CATCH_'): m['dry']=1
    for o in c.objects:       # cloth: only the settled shape (absolute keys crash Blender on the farm)
        if o.get('part')=='CLOTH' and o.data.shape_keys: o.shape_key_clear()
    LS.dry_all(c); mask=[o for o in c.objects if o.name.startswith(('MASK_A_shell','MASK_A_teeth'))]; hand=[o for o in c.objects if o.name.startswith('CATCH_hand')]
    skip=set(mask+hand)|{o for o in c.objects if o.get('part')=='EYE' or o.name.startswith(('CATCH_ice','KATANA_A_BLADE'))}
    hm={s.material for o in hand for s in o.material_slots if s.material}
    for o in c.objects:       # materials the hand shares with other parts: own copies
        for s in o.material_slots:
            if o in hand and s.material and any(x.material==s.material for q in c.objects if q not in hand for x in q.material_slots): s.material=s.material.copy()
    import iron; im=iron.iron(); it=iron.iron('CATCH_iron_teeth'); b=next(n for n in it.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); [it.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)+list(b.inputs['Metallic'].links)]; b.inputs['Base Color'].default_value=(.030,.029,.030,1); b.inputs['Metallic'].default_value=.85
    for o in mask:
        for s in o.material_slots: s.material=it if 'teeth' in o.name else im
    rime(im,.62); rime(it,.40)
    for o in hand:
        for s in o.material_slots: rime(s.material,.56,.34,co='rco') if 'lame' in s.material.name else rime(s.material,.40 if 'glove' in s.material.name else .5,.45 if 'glove' in s.material.name else .25, co='rco' if o.data.attributes.get('rco') else 'none')
    print('HAND attrs',[(o.name,[a.name for a in o.data.attributes][:20]) for o in hand]); drops(c); beard(c); head=[o for o in c.objects if o not in skip and o.name.startswith(('KABUTO','MASK','HAIR'))]; rest=[o for o in c.objects if o not in skip and o not in head]; worn(rest+[o for o in head if 'yodare' in o.name])
    h0=set(bpy.data.objects); frost.apply(None,head,snow=.30,frost=.18,mud=.45,caps=True,cell=.002); hc=[o for o in bpy.data.objects if o not in h0]; n0=set(bpy.data.objects); frost.apply(None,rest,snow=.24,frost=.30,mud=.62,caps=True,cell=.004,seed=3)
    thin(c,hc,{s_.material for o in head for s_ in o.material_slots if s_.material},('visor','mabi'),.045,.55)
    thin(c,[o for o in bpy.data.objects if o not in n0],{s_.material for o in rest for s_ in o.material_slots if s_.material})
    g=bpy.data.node_groups.get('WORLD_FROST')
    if g:       # dusk: old, thin snow on black armour, not plaster
        g.name='CATCH_FROST'
        k_=0      # the painted patch layer follows the snow amount twice as strongly: at .05 only traces are left, the clumps are real geometry
        for n in g.nodes:
            if n.type=='MATH' and n.operation=='SUBTRACT' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type=='GROUP_INPUT' and n.inputs[0].links[0].from_socket.name=='Snow':
                for l in n.outputs[0].links:
                    if l.to_node.type=='MATH' and l.to_node.operation=='MULTIPLY': l.to_node.inputs[1 if l.to_socket==l.to_node.inputs[0] else 0].default_value=1.75; k_+=1
        print('SNOW paint layer damped',k_)
        for n in g.nodes:
            if n.type=='MIX' and n.data_type=='RGBA':
                for i in n.inputs:
                    if i.type=='RGBA' and not i.is_linked and min(i.default_value[:3])>.6: i.default_value=[x*.66 for x in i.default_value[:3]]+[1]

"""Shared modelling utilities. All MACHINES dimensions are metres, all paint colours sRGB."""
import sys, os, json, random, math
from math import sin,cos,pi,tau,sqrt,radians,atan2
from pathlib import Path
import bpy, bmesh
from mathutils import Matrix,Vector,Euler
from mathutils.geometry import tessellate_polygon
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'common'))
import ct
cache={}
art={}
seat='MACHINES'
col=None
pre='MACHINES_'
ev={}
def begin(name,zone):
    global col,top,pre,sc
    pre=seat+'_'+name+'_'
    sc=ct.reset()
    top=ct.coll(name)
    col=ct.coll(name+'.'+zone,top)
    cache.clear()
    art.clear()
    ev.clear()
    for e in ct.events(): ev[e['id']]=e
    bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
    return sc
def zone(name):
    global col
    col=ct.coll(top.name+'.'+name,top)
def save(name):
    sc.frame_set(ct.F_START)
    for a in bpy.data.actions:
        if not a.name.startswith(seat):a.name=pre+a.name
    print('MACHINES',len(bpy.data.objects),'objects, unique mesh triangles',sum(sum(len(p.vertices)-2 for p in m.polygons) for m in bpy.data.meshes))
    for i in bpy.data.images:
        if i.source=='FILE' and not i.packed_file:i.pack()
    return ct.save(seat,name+'.blend')
def rgb(value):
    if isinstance(value,str): value=tuple(int(value.strip('#')[i:i+2],16)/255 for i in (0,2,4))
    return tuple((x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4) for x in value[:3])+(1,)
def node(nt,kind,x=0,y=0,**props):
    n=nt.nodes.new('ShaderNode'+kind); n.location=(x,y)
    for k,v in props.items():setattr(n,k,v)
    return n
def connect(nt,inp,v):
    if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,inp)
    else:inp.default_value=v
def mathn(nt,op,*vals):
    n=node(nt,'Math',operation=op)
    for s,v in zip(n.inputs,vals):connect(nt,s,v)
    return n.outputs[0]
def mix(nt,a,b,fac,blend='MIX'):
    n=node(nt,'MixRGB',blend_type=blend)
    for s,v in zip(n.inputs,(fac,a,b)):connect(nt,s,rgb(v) if isinstance(v,str) else v)
    return n.outputs[0]
def ramp(nt,v,lst):
    n=node(nt,'ValToRGB')
    r=n.color_ramp
    for i,(pos,c) in enumerate(lst):
        el=r.elements[i] if i<2 else r.elements.new(pos)
        el.position=pos
        el.color=rgb(c) if isinstance(c,str) else (c,c,c,1) if isinstance(c,(float,int)) else c
    connect(nt,n.inputs[0],v)
    return n.outputs[0]
def tex(nt,stem,raw=False,uv=None,inter='Linear'):
    if stem not in art:
        im=bpy.data.images.load(str(HERE/'art'/ (stem+'.png')))
        im.name=pre+stem
        if raw:im.colorspace_settings.name='Non-Color'
        im.pack()
        art[stem]=im
    n=node(nt,'TexImage',image=art[stem],interpolation=inter)
    if uv is not None:connect(nt,n.inputs['Vector'],uv)
    return n.outputs[0]
def noise(nt,scale,detail=3,v=None):
    n=node(nt,'TexNoise')
    n.inputs['Scale'].default_value=scale
    n.inputs['Detail'].default_value=detail
    n.inputs['Roughness'].default_value=.646
    if v is None:v=node(nt,'TexCoord').outputs['Object']
    connect(nt,n.inputs[0],v)
    return n.outputs[0]
def relief(nt,bs,h,amount=.0004,strength=.57):
    n=node(nt,'Bump')
    n.inputs['Distance'].default_value=amount
    n.inputs['Strength'].default_value=strength
    connect(nt,n.inputs['Height'],h)
    connect(nt,bs.inputs['Normal'],n.outputs[0])
def base(name,c='818181',rough=.4,metal=0):
    m=bpy.data.materials.new(pre+name)
    m.use_nodes=True
    nt=m.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=rgb(c)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    return m,nt,bs
def aged(name,c,d,rough=.42,metal=.0,scale=31,bump=.00048,patina=None,dust=None):
    m,nt,bs=base(name,c,rough,metal)
    t=node(nt,'TexCoord').outputs['Object']
    if name in ('Cast riser','Cleats','Nose inserts'):
        rnd=node(nt,'ObjectInfo').outputs['Random']
        v=node(nt,'VectorMath',operation='ADD')
        connect(nt,v.inputs[0],t);connect(nt,v.inputs[1],mathn(nt,'MULTIPLY',rnd,5.1))
        t=v.outputs[0]
    h=noise(nt,scale,3.35,t)
    p=noise(nt,749,1.6,t)
    x=mathn(nt,'ADD',mathn(nt,'MULTIPLY',h,.75),mathn(nt,'MULTIPLY',p,.25))
    points=[(.24,d),(.63,c)]
    if patina:points=[(.274,patina),(.36,d),(.6,c),(.76,d)]
    colr=ramp(nt,x,points)
    r=ramp(nt,x,[(.3,min(.97,rough+.32)),(.66,max(.09,rough-.13))])
    if dust:
        normal=node(nt,'NewGeometry').outputs['Normal']
        z=node(nt,'SeparateXYZ');connect(nt,z.inputs[0],normal)
        mask=mathn(nt,'MULTIPLY',ramp(nt,z.outputs[2],[(.47,0.),(.98,.85)]),ramp(nt,h,[(.2,.29),(.79,1.)]))
        colr=mix(nt,colr,dust,mask);r=mix(nt,r,(.92,.92,.92,1),mask)
        if metal:connect(nt,bs.inputs['Metallic'],mathn(nt,'SUBTRACT',metal,mask))
    connect(nt,bs.inputs['Base Color'],colr)
    connect(nt,bs.inputs['Roughness'],r)
    if bump:relief(nt,bs,p,bump)
    return m
def lamp(name,c,watts,metal=.0):
    m,nt,bs=base(name,c,.31,metal)
    bs.inputs['Emission Color'].default_value=rgb(c)
    connect(nt,bs.inputs['Emission Strength'],mathn(nt,'MULTIPLY',ct.lit_node(nt).outputs['Fac'],watts))
    return m
def thin(name,tint='f4f7f3',rough=.105,fac=.06):
    m,nt,bs=base(name,'e7e6dd',rough,1)
    tr=node(nt,'BsdfTransparent')
    tr.inputs[0].default_value=rgb(tint)
    f=node(nt,'Fresnel');f.inputs[0].default_value=1.49
    mixs=node(nt,'MixShader')
    connect(nt,mixs.inputs[0],mathn(nt,'ADD',fac,mathn(nt,'MULTIPLY',f.outputs[0],.53)))
    connect(nt,mixs.inputs[1],tr.outputs[0]);connect(nt,mixs.inputs[2],bs.outputs[0])
    connect(nt,nt.nodes.get('Material Output').inputs['Surface'],mixs.outputs[0])
    return m
def obj(name,data=None,p=None,loc=(0,0,0),rot=None):
    o=bpy.data.objects.new(pre+name,data)
    col.objects.link(o)
    if p is not None:o.parent=p
    o.location=loc
    if rot is not None:o.rotation_euler=rot
    if not data:o.empty_display_size=.044
    return o
def empty(name,p=None,loc=(0,0,0),rot=None):return obj(name,None,p,loc,rot)
def geometry(name,vs,fs,mat=None,bev=0,smooth=False,segments=2,mi=None):
    me=bpy.data.meshes.new(pre+name)
    me.from_pydata(vs,[],fs)
    if mat:
        for m in (mat if isinstance(mat,(tuple,list)) else [mat]):me.materials.append(m)
    if mi is not None:me.polygons.foreach_set('material_index',mi)
    me.update()
    if bev:
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        targets=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>.38]
        if targets:
            r=bmesh.ops.bevel(bm,geom=targets,offset=bev,segments=segments,affect='EDGES',clamp_overlap=True,profile=.51)
            for face in r['faces']:face.smooth=True
        bm.to_mesh(me);bm.free()
        me.update()
    if smooth:
        for poly in me.polygons:poly.use_smooth=True
    return me
def mesh(name,vs,fs,mat,p=None,loc=(0,0,0),rot=None,bev=0,smooth=False,segments=2,mi=None):
    return obj(name,geometry(name,vs,fs,mat,bev,smooth,segments,mi),p,loc,rot)
cube_faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def box(name,loc,size,mat,p=None,b=0,rot=None,s=2):
    k=('box',tuple(size),mat,b,s)
    if k not in cache:
        x,y,z=[n/2 for n in size]
        cache[k]=geometry(name,[(a,c,d) for a in (-x,x) for c in (-y,y) for d in (-z,z)],cube_faces,mat,b,False,s)
    return obj(name,cache[k],p,loc,rot)
def block_batch(name,boxes,mat,p=None,b=0):
    v=[];f=[];mi=[]
    for loc,dims,r,idx in boxes:
        i=len(v);x,y,z=[n*.5 for n in dims]
        t=Euler(r).to_matrix() if r else Matrix.Identity(3)
        v.extend(Vector(loc)+t@Vector((a,c,d)) for a in (-x,x) for c in (-y,y) for d in (-z,z))
        f.extend(tuple(i+j for j in face) for face in cube_faces)
        mi.extend([idx]*6)
    return mesh(name,v,f,mat,p,bev=b,mi=mi)
def lathe(name,profile,mat,p=None,loc=(0,0,0),n=64,rot=None,closed=False,smooth=True):
    k=('lathe',tuple(profile),mat,n,closed,smooth)
    if k not in cache:
        v=[(r*cos(tau*j/n),r*sin(tau*j/n),z) for r,z in profile for j in range(n)]
        f=[]
        for i in range(len(profile)-int(not closed)):
            a=i*n;c=(i+1)%len(profile)*n
            f.extend((a+j,a+(j+1)%n,c+(j+1)%n,c+j) for j in range(n))
        if not closed:
            f+=[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]
        me=geometry(name,v,f,mat)
        if smooth:
            for i,poly in enumerate(me.polygons):
                row=i//n
                if row<len(profile)-1:
                    poly.use_smooth=abs(profile[row][1]-profile[row+1][1])>1e-7
        cache[k]=me
    return obj(name,cache[k],p,loc,rot)
def cylinder(name,loc,r,h,mat,p=None,n=32,b=0,rot=None):
    z=h/2
    profile=[(r,-z),(r,z)] if not b else [(r-b,-z),(r-.28*b,-z+.27*b),(r,-z+b),(r,z-b),(r-.28*b,z-.27*b),(r-b,z)]
    return lathe(name,profile,mat,p,loc,n,rot)
def ring(name,r,z,t,mat,p,n=96,seg=8,loc=(0,0,0),rot=None):
    return lathe(name,[(r+t*cos(i*tau/seg),z+t*sin(i*tau/seg)) for i in range(seg)],mat,p,loc,n,rot,True)
def line(name,pts,t,mat,p=None,cyclic=False,res=1):
    c=bpy.data.curves.new(pre+name,'CURVE');c.dimensions='3D';c.bevel_depth=t
    c.bevel_resolution=res;c.resolution_u=1;c.use_fill_caps=True
    if mat:c.materials.append(mat)
    ss=c.splines.new('POLY');ss.points.add(len(pts)-1);ss.use_cyclic_u=cyclic
    for v,xyz in zip(ss.points,pts):v.co=tuple(xyz[:3])+(1,);v.radius=xyz[3] if len(xyz)==4 else 1
    return obj(name,c,p)
def prism(name,pts,z,h,mat,p=None,b=.0,rot=None,loc=(0,0,0)):
    if sum(x*pts[(i+1)%len(pts)][1]-y*pts[(i+1)%len(pts)][0] for i,(x,y) in enumerate(pts))<0:pts=pts[::-1]
    n=len(pts)
    v=[(x,y,zz) for zz in (z-h/2,z+h/2) for x,y in pts]
    f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    f.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return mesh(name,v,f,mat,p,loc,rot,b)
def ball(name,loc,r,mat,p=None,n=16,rot=None):
    k=('ball',n,mat)
    if k not in cache:
        bm=bmesh.new()
        bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=max(5,n//2),radius=1)
        me=bpy.data.meshes.new(pre+name);bm.to_mesh(me);bm.free()
        me.materials.append(mat)
        for poly in me.polygons:poly.use_smooth=True
        cache[k]=me
    o=obj(name,cache[k],p,loc,rot)
    o.scale=(r,r,r) if isinstance(r,(int,float)) else r
    return o
def specks(name,grains,mat,p=None):
    v=[];f=[]
    for x,y,z,a,b,h in grains:
        i=len(v)
        v.extend(((x+a,y,z),(x,y+b,z),(x-a,y,z),(x,y-b,z),(x+.11*a,y,z+h),(x,y-.17*b,z-h)))
        f.extend((i+j,i+(j+1)%4,i+4) for j in range(4))
        f.extend((i+(j+1)%4,i+j,i+5) for j in range(4))
    return mesh(name,v,f,mat,p,smooth=True) if v else None
def uv_xy(ob,dimx,dimy,off=(.5,.5),axes=(0,1)):
    me=ob.data;uvs=me.uv_layers.new(name='UVMap')
    for l in me.loops:
        a=me.vertices[l.vertex_index].co
        uvs.data[l.index].uv=(off[0]+a[axes[0]]/dimx,off[1]+a[axes[1]]/dimy)
def key(o,attr,fr,value,idx=-1):
    if idx<0:setattr(o,attr,value)
    else:getattr(o,attr)[idx]=value
    o.keyframe_insert(attr,frame=fr,index=idx)
def mark(o,event,kind='bulb',power=1):
    ct.tag_lamp(o,event,kind,power)
    return o
def dupe_tree(source,dest,skip=()):
    lookup={source:dest}
    todo=list(source.children)
    while todo:
        s=todo.pop()
        if s in skip:continue
        cp=s.copy();cp.parent=lookup[s.parent];col.objects.link(cp);lookup[s]=cp
        todo.extend(s.children)
    return lookup

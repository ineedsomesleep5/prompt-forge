"""TABLE seat helpers: math-to-nodes, material shorthand, mesh builders."""
import bpy, os, math, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); TEX=os.path.join(HERE,'tex'); OUT=os.path.join(HERE,'out'); WORK=os.path.join(HERE,'work')
def lin(h): return tuple((lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
class V:
    """a float socket (or number) with python operators, works in shader and geometry trees"""
    def __init__(s,nt,k): s.nt,s.k=nt,k
    def _m(s,op,*a,clamp=False):
        n=s.nt.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        for i,x in enumerate((s,)+a):
            x=x.k if isinstance(x,V) else x
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: s.nt.links.new(x,n.inputs[i])
        return V(s.nt,n.outputs[0])
    def __add__(s,o): return s._m('ADD',o)
    __radd__=__add__
    def __mul__(s,o): return s._m('MULTIPLY',o)
    __rmul__=__mul__
    def __sub__(s,o): return s._m('SUBTRACT',o)
    def __rsub__(s,o): return V(s.nt,o)._m('SUBTRACT',s)
    def __truediv__(s,o): return s._m('DIVIDE',o)
    def __rtruediv__(s,o): return V(s.nt,o)._m('DIVIDE',s)
    def __pow__(s,o): return s._m('POWER',o)
    def __neg__(s): return s*-1.0
    def exp(s): return s._m('EXPONENT')
    def sin(s): return s._m('SINE')
    def cos(s): return s._m('COSINE')
    def abs(s): return s._m('ABSOLUTE')
    def sqrt(s): return s._m('SQRT')
    def max(s,o): return s._m('MAXIMUM',o)
    def min(s,o): return s._m('MINIMUM',o)
    def gt(s,o): return s._m('GREATER_THAN',o)
    def lt(s,o): return s._m('LESS_THAN',o)
    def floor(s): return s._m('FLOOR')
    def fract(s): return s._m('FRACT')
    def atan2(s,o): return s._m('ARCTAN2',o)
    def clip(s): return s._m('ADD',0.0,clamp=True)
    def ss(s,a,b):
        n=s.nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; n.inputs[1].default_value=a; n.inputs[2].default_value=b
        if isinstance(s.k,(int,float)): n.inputs[0].default_value=s.k
        else: s.nt.links.new(s.k,n.inputs[0])
        return V(s.nt,n.outputs[0])
class Mat:
    def __init__(s,name):
        o=bpy.data.materials.get(name)
        if o: bpy.data.materials.remove(o)
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.nt=s.m.node_tree; s.nt.nodes.clear(); s.L=s.nt.links
        s.out=s.n('OutputMaterial'); s._co=None
    def n(s,t,**kw):
        x=s.nt.nodes.new('ShaderNode'+t)
        for k,v in kw.items(): setattr(x,k,v)
        return x
    def set(s,sock,v):
        if isinstance(v,V): v=v.k
        if isinstance(v,(int,float)) and hasattr(sock,'default_value') and hasattr(sock.default_value,'__len__'): sock.default_value=(v,)*len(sock.default_value) if len(sock.default_value)==3 else (v,v,v,1)
        elif isinstance(v,(int,float,tuple,list)): sock.default_value=v
        else: s.L.new(v,sock)
    def bsdf(s,**kw):
        b=s.n('BsdfPrincipled');
        for k,v in kw.items(): s.set(b.inputs[k.replace('_',' ')],v)
        return b
    def node(s,t,inp=None,out=0,**kw):
        x=s.n(t,**kw)
        for k,v in (inp or {}).items(): s.set(x.inputs[k],v)
        return x.outputs[out]
    def co(s,kind='Object'):
        if s._co is None: s._co=s.n('TexCoord')
        return s._co.outputs[kind]
    def xyz(s,v=None):
        x=s.n('SeparateXYZ'); s.L.new(v or s.co(),x.inputs[0]); return [V(s.nt,o) for o in x.outputs]
    def vec(s,x,y,z):
        c=s.n('CombineXYZ')
        for i,v in enumerate((x,y,z)): s.set(c.inputs[i],v)
        return c.outputs[0]
    def noise(s,scale,detail=3,rough=.5,v=None,dist=0,out=0,dim='3D',w=None):
        x=s.n('TexNoise',noise_dimensions=dim); s.L.new(v or s.co(),x.inputs['Vector']); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=detail; x.inputs['Roughness'].default_value=rough; x.inputs['Distortion'].default_value=dist
        if w is not None: s.set(x.inputs['W'],w)
        return V(s.nt,x.outputs[out])
    def vor(s,scale,v=None,feature='F1',out='Distance',rnd=1):
        x=s.n('TexVoronoi',feature=feature); s.L.new(v or s.co(),x.inputs['Vector']); x.inputs['Scale'].default_value=scale; x.inputs['Randomness'].default_value=rnd
        o=x.outputs[out]; return V(s.nt,o) if out=='Distance' else o
    def mapv(s,v=None,scale=(1,1,1),loc=(0,0,0),rot=(0,0,0)):
        x=s.n('Mapping'); s.L.new(v or s.co(),x.inputs[0]); x.inputs['Scale'].default_value=scale; x.inputs['Location'].default_value=loc; x.inputs['Rotation'].default_value=rot; return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('Mix',data_type='RGBA',blend_type=mode); s.set(x.inputs[0],f); s.set(x.inputs[6],a); s.set(x.inputs[7],b); return x.outputs[2]
    def img(s,path,v=None,data=False,interp='Cubic',ext='REPEAT',out=0):
        x=s.n('TexImage'); im=bpy.data.images.load(path,check_existing=True); im.colorspace_settings.name='Non-Color' if data else 'sRGB'; x.image=im; x.interpolation=interp; x.extension=ext
        s.L.new(v or s.co('UV'),x.inputs[0]); return x.outputs[out]
    def attr(s,name,out='Fac'):
        x=s.n('Attribute',attribute_name=name); o=x.outputs[out]; return V(s.nt,o) if out=='Fac' else o
    def v(s,sock): return V(s.nt,sock)
    def bump(s,h,dist,strength=1,normal=None):
        x=s.n('Bump'); s.set(x.inputs['Height'],h); x.inputs['Distance'].default_value=dist; x.inputs['Strength'].default_value=strength
        if normal: s.L.new(normal,x.inputs['Normal'])
        return x.outputs[0]
    def rand(s): return V(s.nt,s.n('ObjectInfo').outputs['Random'])
    def mixs(s,f,a,b):
        x=s.n('MixShader'); s.set(x.inputs[0],f); s.L.new(a.outputs[0] if hasattr(a,'outputs') else a,x.inputs[1]); s.L.new(b.outputs[0] if hasattr(b,'outputs') else b,x.inputs[2]); return x
    def adds(s,a,b):
        x=s.n('AddShader'); s.L.new(a.outputs[0],x.inputs[0]); s.L.new(b.outputs[0],x.inputs[1]); return x
    def done(s,sh,disp=None):
        s.L.new(sh.outputs[0] if hasattr(sh,'outputs') else sh,s.out.inputs[0]); return s.m
def mesh(name,v,f,mats=(),uv=None,smooth=True,attrs=None,mi=None):
    """v (n,3) metres, f (m,4) or (m,3) int array or a list of arrays of mixed sizes"""
    v=np.asarray(v,np.float32); fl=f if isinstance(f,list) else [f]; fl=[np.asarray(x,np.int32) for x in fl if len(x)]
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
    li=np.concatenate([x.ravel() for x in fl]); tot=np.concatenate([np.full(len(x),x.shape[1],np.int32) for x in fl]); st=np.concatenate([[0],np.cumsum(tot)[:-1]]).astype(np.int32)
    me.loops.add(len(li)); me.loops.foreach_set('vertex_index',li); me.polygons.add(len(tot)); me.polygons.foreach_set('loop_start',st); me.polygons.foreach_set('loop_total',tot)
    me.polygons.foreach_set('use_smooth',np.full(len(tot),smooth))
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); uv=np.asarray(uv,np.float32); l.data.foreach_set('uv',(uv[li] if len(uv)==len(v) else uv).ravel())
    for k,a in (attrs or {}).items():
        at=me.attributes.new(k,'FLOAT','POINT'); at.data.foreach_set('value',np.asarray(a,np.float32).ravel())
    for m in mats: me.materials.append(m)
    me.update(); me.validate(); return me
def grid_faces(nu,nv,wrap=False):
    """verts indexed i*nv+j, i along u (wraps if asked), j along v"""
    i=np.arange(nu if wrap else nu-1); j=np.arange(nv-1); I,J=np.meshgrid(i,j,indexing='ij'); I,J=I.ravel(),J.ravel(); K=(I+1)%nu
    return np.stack([I*nv+J,K*nv+J,K*nv+J+1,I*nv+J+1],1)
def obj(name,me,col,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1),parent=None):
    o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler=rot; o.scale=scale; col.objects.link(o)
    if parent: o.parent=parent
    return o
def coll(name,parent=None):
    c=bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c); return c
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def tubes(paths,rad,sides=5,closed=False):
    """many polylines (k,n,3) -> one mesh of tubes, rad scalar or (k,n)"""
    P=np.asarray(paths,np.float64); k,n,_=P.shape; T=np.gradient(P,axis=1); T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-12
    up=np.where(np.abs(T[...,2:3])>.9,np.array([1.,0,0]),np.array([0,0,1.])); A=np.cross(T,up); A/=np.linalg.norm(A,axis=2,keepdims=True)+1e-12; B=np.cross(T,A)
    a=np.arange(sides)*2*np.pi/sides; rad=np.broadcast_to(np.asarray(rad,float),(k,n))[...,None,None]
    v=P[:,:,None]+rad*(np.cos(a)[None,None,:,None]*A[:,:,None]+np.sin(a)[None,None,:,None]*B[:,:,None])
    ix=np.arange(k*n*sides).reshape(k,n,sides); j=(np.arange(sides)+1)%sides
    f=np.stack([ix[:,:-1,:],ix[:,:-1,j],ix[:,1:,j],ix[:,1:,:]],-1).reshape(-1,4)
    return v.reshape(-1,3),f
def join(parts):
    """[(v,f), ...] -> v, list of faces by size"""
    vs,fs,o=[],{},0
    for v,f in parts:
        for x in (f if isinstance(f,list) else [f]): fs.setdefault(np.asarray(x).shape[1],[]).append(np.asarray(x)+o)
        vs.append(v); o+=len(v)
    return np.concatenate(vs),[np.concatenate(x) for x in fs.values()]
def lathe(prof,n=64,close=False):
    """prof (m,2) r,z -> v,f"""
    p=np.asarray(prof,float); a=np.arange(n)*2*np.pi/n; v=np.stack([p[None,:,0]*np.cos(a)[:,None],p[None,:,0]*np.sin(a)[:,None],np.broadcast_to(p[None,:,1],(n,len(p)))],-1).reshape(-1,3)
    return v,grid_faces(n,len(p),True)
def round_prof(pts,r,k=4):
    """fillet the corners of an open (m,2) polyline with radius r"""
    pts=[np.array(p,float) for p in pts]; out=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        u,w=a-b,c-b; lu,lw=np.linalg.norm(u),np.linalg.norm(w); q=min(r,lu*.45,lw*.45); p0,p1=b+u/lu*q,b+w/lw*q
        for t in np.linspace(0,1,k+1): out.append((1-t)**2*p0+2*t*(1-t)*b+t*t*p1)
    return np.array(out+[pts[-1]])
def rbox(sx,sy,sz,b=.002,seg=2):
    """box centred on origin with bevelled edges -> bpy mesh data (v,f lists)"""
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if b>0: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(b,sx*.45,sy*.45,sz*.45),segments=seg,profile=.5,affect='EDGES')
    bm.verts.index_update(); v=np.array([x.co[:] for x in bm.verts]); d={}
    for p in bm.faces: d.setdefault(len(p.verts),[]).append([x.index for x in p.verts])
    bm.free(); return v,[np.array(x) for x in d.values()]
def xf(p,loc=(0,0,0),rot=(0,0,0)):
    from mathutils import Euler
    v,f=p; return (np.asarray(v)@np.array(Euler(rot).to_matrix()).T+np.array(loc),f)
def save(path):
    tmp=path[:-6]+'.tmp.blend'; bpy.ops.wm.save_as_mainfile(filepath=tmp,compress=False,check_existing=False); os.replace(tmp,path); print('SAVED',path,os.path.getsize(path)//1000,'kB')

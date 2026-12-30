p = 'work/ARCHER/hair/hairlib.py'; s = open(p, encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
rep("t.default_value=0\n    I.new_socket('Geometry',in_out='OUTPUT'", "t.default_value=0; kk=I.new_socket('Kick',in_out='INPUT',socket_type='NodeSocketFloat'); kk.default_value=0\n    I.new_socket('Geometry',in_out='OUTPUT'")
rep("    L(gi.outputs['Geometry'],sp.inputs[0]); L(cur,sp.inputs['Offset'])", "    n=N('ShaderNodeVectorMath'); n.operation='MULTIPLY_ADD'; L(at('kick'),n.inputs[0]); L(gi.outputs['Kick'],n.inputs[1]); L(cur,n.inputs[2]); cur=n.outputs[0]      # the drawing arm flies back under the hair that lies on it\n    L(gi.outputs['Geometry'],sp.inputs[0]); L(cur,sp.inputs['Offset'])")
rep("def set_time(o,t,frame=None):\n    m=o.modifiers.get('HAIR_motion'); g=m.node_group; k=next(i.identifier for i in g.interface.items_tree if i.name=='Time' and i.in_out=='INPUT')", "def set_time(o,t,frame=None,name='Time'):\n    m=o.modifiers.get('HAIR_motion'); g=m.node_group; k=next(i.identifier for i in g.interface.items_tree if i.name==name and i.in_out=='INPUT')")
rep("def drops(name,", '''def snowbits(name,co,F,mat,coll=None,kick=None,n=1500,seed=5):
    """snow caught in the mane: crumbs and small clumps on hairs that see the sky, in families; they ride on their hair. co (D,N,M,3) rest head space"""
    import bmesh
    r=np.random.default_rng(seed); W=co[0]@F[:3,:3].T+F[:3,3]; Nn,M=W.shape[:2]; P=W[:,1:-1].reshape(-1,3); q=np.floor(P[:,:2]/.005).astype(int); q-=q.min(0); key=q[:,0]*(q[:,1].max()+1)+q[:,1]; top=np.full(key.max()+1,-9.); np.maximum.at(top,key,P[:,2]); ok=P[:,2]>top[key]-.004
    fr=sum(np.sin(P@(r.normal(size=3)*k)+r.uniform(0,6.28)) for k in (38,38,55,70,120))/2.2; ok&=(fr>.25); T=np.gradient(W,axis=1); T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-9; flat=1-np.abs(T[:,1:-1].reshape(-1,3)[:,2]); c=np.nonzero(ok)[0]; pr=(.06+flat[c]**1.3)*(fr[c]-.15); pick=r.choice(c,min(n,len(c)),replace=False,p=pr/pr.sum()); i,j=pick//(M-2),pick%(M-2)+1
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=2,radius=1); v=np.array([x.co for x in b.verts]); f=np.array([[x.index for x in q_.verts] for q_ in b.faces]); b.free(); K=len(i); m=len(v)
    R=np.clip(np.exp(r.normal(np.log(.00125),.55,K)),.0004,.0050); d=co[0,i,np.minimum(j+1,M-1)]-co[0,i,j-1]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; up=(np.linalg.inv(F[:3,:3])@np.array([0,0,1.])); sd=np.cross(d,up); sd/=np.linalg.norm(sd,axis=1)[:,None]+1e-9; nn=np.cross(sd,d)
    A=np.stack([r.uniform(1.,2.1,K),r.uniform(.7,1.2,K),r.uniform(.5,.9,K)],1); bump=1+.30*np.sin(v[None]@r.normal(size=(K,3,1))[...,0].reshape(K,3,1)*2.6+r.uniform(0,6.28,(K,1,1)))[...,0]+r.normal(0,.09,(K,m)); u=v[None]*A[:,None]*bump[...,None]
    X=(d[:,None]*u[...,:1]+sd[:,None]*u[...,1:2]+nn[:,None]*(u[...,2:]+.35))*R[:,None,None]+co[0,i,j][:,None]; me=bpy.data.meshes.new(name); FF=(f[None]+np.arange(K)[:,None,None]*m).reshape(-1,3); me.vertices.add(K*m); me.vertices.foreach_set('co',X.astype('f4').ravel()); me.loops.add(FF.size); me.loops.foreach_set('vertex_index',FF.ravel().astype('i4')); me.polygons.add(len(FF)); me.polygons.foreach_set('loop_start',np.arange(0,FF.size,3,dtype='i4')); me.polygons.foreach_set('use_smooth',np.ones(len(FF),bool)); me.update()
    for a in range(1,len(co)): me.attributes.new(f'c{a}','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.repeat(co[a,i,j],m,0).astype('f4').ravel())
    if kick is not None: me.attributes.new('kick','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.repeat(kick[i,j],m,0).astype('f4').ravel())
    me.materials.append(mat); o=bpy.data.objects.new(name,me); (coll or bpy.context.scene.collection).objects.link(o); add_motion(o); print('SNOWBITS',K,'of',ok.sum()); return o
def drops(name,''')
open(p, 'w', encoding='utf8').write(s)
p = 'work/ARCHER/hair/build.py'; s = open(p, encoding='utf8').read()
rep("o,w,F=H.mane('DRAW',c); bpy.data.objects.remove(w)\n", """o,w,F=H.mane('DRAW',c); bpy.data.objects.remove(w)
import numpy as np
d=np.load(P('work/ARCHER/hair','mane_DRAW.npz')); co=d['co'].astype('f8'); T=.92; W=sum(co[i]*T**i for i in range(len(co)))@F[:3,:3].T+F[:3,3]
a,b_=np.array([-.224,-.043,1.456]),np.array([-.446,.013,1.430]); ab=b_-a; u=np.clip(((W-a)@ab)/(ab@ab),0,1); D=np.linalg.norm(W-a-u[...,None]*ab,axis=2); x=np.clip((.125-D)/.075,0,1); k=x*x*(3-2*x)
for j in range(1,k.shape[1]): k[:,j]=np.maximum(k[:,j],k[:,j-1]*.90)      # what lies on the arm drags the rest of the lock along
kick=(k[...,None]*np.array([-.17,-.025,.045]))@np.linalg.inv(F[:3,:3]).T; o.data.attributes.new('kick','FLOAT_VECTOR','POINT').data.foreach_set('vector',kick.astype('f4').ravel()); print('KICK',(k>.5).mean(), 'hair x<-.2 at hand height', ((W[...,2]<1.52)&(W[...,0]>-.27)&(W[...,1]<.0)).mean())
sm=bpy.data.materials.new('ARCHER_hairsnow'); sm.use_nodes=True; q=next(n for n in sm.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value=(.76,.79,.82,1); q.inputs['Roughness'].default_value=.62; q.inputs['Subsurface Weight'].default_value=.25; q.inputs['Subsurface Radius'].default_value=(.002,.0025,.003)
H.snowbits('HAIR_B_DRAW_manesnow',co,F,sm,c,kick)['bone']='head'
""")
rep("(.46,.42,.35),(.64,.60,.52),(.78,.75,.68)", "(.34,.30,.24),(.58,.53,.45),(.78,.75,.68)")
open(p, 'w', encoding='utf8').write(s)
p = 'work/ARCHER/bdraw.py'; s = open(p, encoding='utf8').read()
rep("""        if '_mane' in o.name and '--noanim' not in A:
            sys.path.insert(0, P('work', 'ARCHER', 'hair')); import hairlib as H
            for f in range(0, 173): H.set_time(o, min(1., path.tw(f) / 1.04), frame=f)""", """        if '_mane' in o.name and '--noanim' not in A:
            sys.path.insert(0, P('work', 'ARCHER', 'hair')); import hairlib as H
            for f in range(0, 173): H.set_time(o, min(1., path.tw(f) / 1.04), frame=f); H.set_time(o, 1 - math.exp(-(tau(f) / .030) ** 1.7), frame=f, name='Kick')""")
open(p, 'w', encoding='utf8').write(s)

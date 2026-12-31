"""A2 optical bench. Runs independently of the other seats, via the render queue."""
import sys, os, ctypes, time, math, random
if sys.platform == 'win32':
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
from pathlib import Path
from math import sin,cos,pi,radians
import bpy, bmesh
from mathutils import Vector
A=Path(__file__).resolve().parent
sys.path[:0]=[str(A),str(A.parents[1]/'common')]
import freefall_common as ff
rng=random.Random(92)
S=bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
L=S.collection
T=A/'lab'
T.mkdir(exist_ok=True)
S.world=bpy.data.worlds.new("A2_Bench")
S.world.color=(.006,.003,.002)
# One mesh per material for the stand-in theatre.
class Batch:
    def __init__(self): self.v=[]; self.f=[]
    def add(self,verts,faces):
        n=len(self.v); self.f.extend(tuple(i+n for i in face) for face in faces); self.v.extend(verts)
    def box(self,x,y,z,w,d,h,a):
        self.add([(x+w*i*cos(a)*.5+d*j*sin(a)*.5,y-w*i*sin(a)*.5+d*j*cos(a)*.5,z+h*k*.5) for i in (-1,1) for j in (-1,1) for k in (-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)])
    def ball(self,x,y,z,r,d=1.,m=8):
        self.add([(x+r*sin(b*pi/5)*cos(a*2*pi/m),y+r*sin(b*pi/5)*sin(a*2*pi/m),z+r*d*cos(b*pi/5)) for b in range(6) for a in range(m)],[(a+b*m,a+(b+1)*m,(a+1)%m+(b+1)*m,(a+1)%m+b*m) for b in range(5) for a in range(m)])
    def make(self,n,m,xyz=(0,0,0),rot=(0,0,0)):
        me=bpy.data.meshes.new('A2_'+n)
        me.from_pydata(self.v,[],self.f); me.update()
        me.materials.append(m)
        o=bpy.data.objects.new(me.name,me); L.objects.link(o)
        o.location=xyz; o.rotation_euler=rot
        return o

def emit(name,col,power=1):
    m=bpy.data.materials.new('A2_test_'+name); m.use_nodes=True
    m.cycles.emission_sampling='NONE'
    nt=m.node_tree; n=nt.nodes.new("ShaderNodeEmission")
    n.inputs[0].default_value=(*col,1); n.inputs[1].default_value=power
    nt.links.new(n.outputs[0],nt.nodes.get("Material Output").inputs[0])
    return m

def cam(p,target,f,aperture=None,focus=None):
    c=bpy.data.cameras.new("A2_lens"); o=bpy.data.objects.new(c.name,c); L.objects.link(o)
    o.location=p; o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    c.lens=f; c.clip_start=.002; c.clip_end=150
    if aperture:
        c.dof.use_dof=True; c.dof.aperture_fstop=aperture; c.dof.focus_distance=focus
        c.dof.aperture_blades=11; c.dof.aperture_ratio=1.035; c.dof.aperture_rotation=.22
    S.camera=o; return c

def area(p,target,size,sy,color,power,shape='RECTANGLE'):
    l=bpy.data.lights.new('A2_pin','AREA'); l.shape=shape; l.size=size; l.size_y=sy
    o=bpy.data.objects.new(l.name,l); L.objects.link(o)
    o.location=p; o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    l.color=color; l.energy=power;return o

def room():
    palette=[(.009,.003,.002),(.075,.007,.004),(.16,.043,.009),(.49,.18,.041),(.033,.008,.003),(4,1.6,.48),(10,4.75,1.7),(29,12.2,4),(.4,.05,.01),(.026,.002,.001)]
    batches=[Batch() for _ in palette]
    for i in range(-23,24):
        a=i*pi/40
        def box(k,r,z,w,d,h):
            batches[k].box(r*sin(a), r*cos(a)+2,z,w,d,h,a)
        def lamp(k,r,z,s=0.,sz=.095):
            batches[k].ball(r*sin(a)+s*cos(a),r*cos(a)+2-s*sin(a),z,sz,1.5)
        box(0,14,7,1.4,.5,22); box(1,12.22,.5,1.02,.47,2)
        for j in range(5):
            h=1+3.1*j
            box(4,12,h,1.03,.55,1.1)
            box(2,11.71,h,1.03,.05,.61)
            box(1,11.66,h,1,.07,.44)
            for dz in (-.38,.38,.52): box(3,11.6,h+dz,1.01,.06,.065)
            box(8,11.7,h+.47,1.01,.08,.085)
            box(2,12,h+1.37,.08,.43,1.75)
            box(3,11.73,h+1.46,.036,.06,1.75)
            for k in range(7):
                lamp(3,11.53,h-.2+.013*(k-3)**2,(k-3)*.136,.037)
            lamp(3,11.46,h,.0,.106)
            for k in (-1,1):
                lamp(rng.choice([5,6,6,7]),11.45,h+1.2,k*.185,rng.uniform(.038,.066))
                lamp(3,11.50,h+1.01,k*.185,.07)
            lamp(5,11.45,h+.34,.452,.025)
        box(3,11.71,16.55,1.01,.16,.2)
        for j in range(10):
            r=(j+1)*1.15
            box(2 if j%4==1 else 4,r,20-.025*r*r,.085*r,1.45,.3)
            if j==7: lamp(5,r,19.4-.025*r*r,.0,.063)
    for j in range(21):
        for i in range(-18,19):
            if abs(i) in (1,11): continue
            batches[rng.choice((9,1,9))].box(i*.54,3+j*.48,-.7+.06*j+.012*abs(i),.49,.15,.73,0)
    for i,b in enumerate(batches):
        if b.v:b.make('House%d'%i,emit('house%d'%i,palette[i]))

def cut(batch,shape):
    # Facet rings from the culet to the table, axis Y. 
    m=16 if shape!='bead' else 8
    for side in (1,-1):
        if shape=='drop': levels=[(1,0,0),(.975,.001,0),(.8,.005,.39),(.60,.00845,0)]
        elif shape=='spear': levels=[(1,0,0),(.966,.001,0),(.70,.005,0),(.33,.008,0)]
        else: levels=[(1,0,0),(.944,.0005,0),(.67,.0045,0)]
        v=[]; f=[]
        for j,(r,y,offset) in enumerate(levels):
            for i in range(m):
                a=(i+offset)*2*pi/m
                x=sin(a); z=cos(a)
                if shape=='drop':
                    x*=.0167*(1-.38*z); z=.031*z-.007*(1-r)
                elif shape=='spear':
                    x=.011*min(1,max(-1,x*1.43)); z=.052*z
                else: x*=.0088;z*=.0088
                v.append((x*r,side*y,z*r))
                if not j: continue
                a,b=(j-1)*m+i,(j-1)*m+(i+1)%m
                if shape=='drop' and j>1: f.extend(((a,b,a+m),(a+m,b,b+m)))
                else: f.append((a,b,b+m,a+m))
        f.append(tuple(range((len(levels)-1)*m,len(levels)*m)))
        if side<0: f=[tuple(reversed(face)) for face in f]
        batch.add(v,f)

def lab():
    import materials as mat
    if 'o3' in sys.argv:
        sys.path.insert(0,str(A.parent/'o3'))
        import kinds as K
        K.RHO.update(crystal_hero=3000.,crystal_near=3000.)
        K.teardrop("hero_drop",.036,.062,.022,cls="crystal_hero",rich=True)
        K.spear('spear',.100,.021,.018,cls='crystal_near')
        K.bead('bead',.020,cls='crystal_near')
        print('Bench using O3 cuts')
    area((1.2,.99,9.9),(0,0,10),.12,1.02,(1,.53,.24),18)
    area((-.96,-.16,10.76),(0,0,10),.62,.18,(1,.70,.45),8)
    area((-.59,.79,10.32),(0,0,10),.071,.3,(.69,.85,1),12)
    area((.22,-.43,9.8),(0,0,10),.06,.56,(1,.64,.4),1.5)
    area((.79,.18,10.07),(0,0,10),.08,.45,(1,.9,.78),2)
    brass=mat.get('brass');chain=Batch(); led=[Batch() for _ in range(5)]
    def one(name,x,y,z,ry,rz,m):
        if 'o3' in sys.argv and m!='crystal_far':
            part=K.K['hero_drop' if name=='drop' else name]['m']
            b=Batch();b.add(part.verts().tolist(),part.f)
            obj=b.make(name,mat.get(m),(x,y,10+z),(.025,ry,rz+pi if name=='drop' else rz))
            obj.data.materials.append(brass)
            obj.data.polygons.foreach_set('material_index',part.m)
            obj.data.polygons.foreach_set('use_smooth',part.s)
            return obj
        b=Batch();cut(b,name)
        obj=b.make(name,mat.get(m),(x,y,10+z),(.025,ry,rz))
        if name=='drop': 
            bpy.ops.mesh.primitive_torus_add(major_segments=28,minor_segments=8,major_radius=.0045,minor_radius=.00054,location=(x+sin(ry)*.031,y,10+z+.031),rotation=(0,1.56,0))
            t=bpy.context.object;t.data.materials.append(brass)
            chain.ball(x+sin(ry)*.03,y-.002,10+z+.0278,.0012)
            chain.box(x+sin(ry)*.031,y,10+z+.041,.00086,.00078,.013,0)
        return obj
    one('drop',-.009,0,-.006,-.062,.06,'crystal_hero')
    one('spear',.034,.005,.019,.019,.45,'crystal_near')
    for j in range(-2,3):
        one('bead',-.044,.009,.006+.023*j,.04,.17+j*.17,'crystal_near')
        chain.box(-.044,.009,10+.0175+.023*j,.00083,.0008,.008,0)
        for s in (-1,1): chain.ball(-.044,.009,10+.0175+.023*j+s*.0029,.00114)
    for k in range(29):
        x=rng.uniform(-.32,.32); y=rng.uniform(.065,1.03)
        for j in range(10):
            z=j*.023+rng.uniform(-.009,.0)-.12
            one(rng.choice(('bead','bead','bead','bead','drop')),x+.08*z,y,z,.031,rng.uniform(-1.7,1.7),'crystal_far')
            chain.box(x+.08*z,y,10+z+.0115,.00096,.0009,.014,0)
    chain.make('chain',brass)
    c=cam((0,-.234,10),(0,0,10),63,7.6,.223)
    # Banks of miniature house lamps in defocus.
    for i in range(207):
        x=rng.uniform(-1.35,1.35); y=rng.uniform(.25,6.2); z=rng.uniform(-.62,.63)
        led[rng.randrange(5)].ball(x,y,10+z,rng.uniform(.003,.015),1.3)
    for i,l in enumerate(led):
        m=bpy.data.materials.new('A2_Bench_LED%d'%i)
        m.cycles.emission_sampling='NONE'; g=mat.Graph(m)
        g.finish(g.emission((1,.32+.082*i,.10+.046*i),g.mul(mat.pupil(g,c),rng.uniform(4,11))))
        l.make('lightbox',m)
    return c

def snap(tag,samples=64,wh=(960,540)):
    ff.setup_render(S,samples,wh,motion_blur=False)
    S.cycles.adaptive_min_samples=min(samples,32); S.cycles.adaptive_threshold=.025
    S.cycles.sample_clamp_indirect=10;S.cycles.sample_clamp_direct=25; S.cycles.blur_glossy=.15
    out=T/(tag+'.exr')
    S.render.filepath=str(out)
    t=time.perf_counter();bpy.ops.render.render(write_still=True)
    print('A2 BENCH',tag,round(time.perf_counter()-t,3))
    ff.save_look_png(out,out.with_suffix('.png'))
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    room()
    if 'room' in args:
        cam((0,-1.4,5.3),(0,11.4,7.8),13)
        snap('house',10,(816,600))
    if 'test' in args:
        c=lab()
        snap('T'+args[-1],int(args[-2]))


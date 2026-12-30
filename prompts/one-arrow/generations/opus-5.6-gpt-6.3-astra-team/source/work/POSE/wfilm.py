"""my men through the FILM camera in workbench (no GPU slot): wfilm.py -- out f,f,f [W] [--px]   (--px = mannequins)"""
import sys; sys.path.insert(0,'core'); sys.path.insert(0,'work/POSE'); from common import *; import json, numpy as np, samurai as S, look_soldier as LS, fighters as FT, ground as G, path as PT, time
a=args(); out=a[0]; F=[int(x) for x in a[1].split(',')]; W=int(a[2]) if len(a)>2 and a[2].isdigit() else 960; t0=time.time(); s=reset(); R={r["n"]:r for r in json.load(open(P("core","cams","FILM.json")))["f"]}
from mathutils import Quaternion
class Win:
    """the two calls fighters.build needs from film.py"""
    def cam(self,f): r=R[f]; q=Quaternion(r["quat"]); return Vector(r["loc"]),q,r["lens"]
    def window(self,p,rad=.6,margin=1.35,near=5.):
        hit=[f for f in F if (lambda c: (Vector(p)-c[0]).length<near or (lambda v: v.z<rad and abs(v.x)<-v.z*18/c[2]*margin+rad)(c[1].inverted()@(Vector(p)-c[0])))(self.cam(f))]; return (min(hit),max(hit)) if hit else (9999,-1)
    def needs(self,a,b,m=1): return any(a<=f<=b for f in F)
    vis=[]
    def show(self,o,a,b): Win.vis.append((o,a,b))
    def cam_at(self,f):
        class C: loc=Vector(R[f]['loc'])
        return C
if os.environ.get("POSE_PLACE"):      # "G6:charge1:270:44.6:2.3" = try another heading / place without touching fighters.json
    d_ = FT.data(); [(d_["groups"][g]["members"][n].__setitem__(5, float(h)), d_["groups"][g].update(x=float(x), y=float(y))) for g, n, h, x, y in (q.split(":") for q in os.environ["POSE_PLACE"].split(","))]; FT.data = lambda: json.loads(json.dumps(d_))
FT.build(Win()); print('LOADED %.0fs'%(time.time()-t0), sum(len(o.data.polygons) for o in s.objects if o.type=='MESH')/1e6,'M faces')
for m in bpy.data.materials:
    if not m.node_tree: continue
    L=list(LS._lits(m)) or [(.2,.2,.2)]; b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None); col=L[0] if not(b and not b.inputs['Base Color'].is_linked) else tuple(b.inputs['Base Color'].default_value[:3]); m.diffuse_color=tuple(min(1,x*3.2+.03) for x in col)+(1,)
    if 'WORLD_snowcap' in m.name: m.diffuse_color=(.9,.92,.95,1)
    if 'POSE_straw' in m.name: m.diffuse_color=(.42,.31,.16,1)
x=np.arange(22,60,.2); y=np.arange(-12,12,.2); X,Y=np.meshgrid(x,y,indexing='ij'); Z=G.ground_z(X,Y); vs=np.stack([X,Y,Z],-1).reshape(-1,3).tolist(); n=len(y); fs=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(x)-1) for j in range(n-1)]; g=S.mat('sn',(.3,.3,.3),.7); g.diffuse_color=(.45,.47,.50,1); S.mesh('GR',vs,fs,s.collection,g)
g2=S.mat('ar',(.6,.4,.2),.7); g2.diffuse_color=(1,.55,.1,1)
cu=bpy.data.curves.new('PATH','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.004; po=cu.splines.new('POLY'); pts=[PT.tip(f) for f in range(250,440,3)]; po.points.add(len(pts)-1); [setattr(p,'co',(*q,1)) for p,q in zip(po.points,pts)]; o=bpy.data.objects.new('PATH',cu); s.collection.objects.link(o); cu.materials.append(g2)
s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.cavity_type='BOTH'; s.display.render_aa='8'; s.world=bpy.data.worlds.new('w'); s.world.color=(.30,.36,.44); sh.background_type='WORLD'
cd=bpy.data.cameras.new('C'); cd.sensor_width=36; cd.clip_start=.02; cd.clip_end=300; co=bpy.data.objects.new('C',cd); s.collection.objects.link(co); s.camera=co; co.rotation_mode='QUATERNION'; s.render.resolution_x=W; s.render.resolution_y=W*9//16; s.view_settings.view_transform='Standard'
for f in F: [setattr(q,'hide_render',not(a_<=f<=b_)) for o_,a_,b_ in Win.vis for q in o_]; r=R[f]; s.frame_set(f); co.location=r["loc"]; co.rotation_quaternion=r["quat"]; cd.lens=r["lens"]; s.render.filepath=P(f'tmp/POSE_wf_{out}_{f:04d}.png'); bpy.ops.render.render(write_still=True)
print('WFILM %.0fs'%(time.time()-t0))

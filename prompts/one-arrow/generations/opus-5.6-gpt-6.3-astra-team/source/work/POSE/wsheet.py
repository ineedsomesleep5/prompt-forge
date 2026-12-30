"""quick workbench look at published men, no GPU slot: wsheet.py -- out NAME,.. az,az [dist] [zc] [lens] [px]"""
import sys; sys.path.insert(0,'core'); sys.path.insert(0,'work/POSE'); from common import *; import samurai as S, look_soldier as LS
a=args(); out=a[0]; names=a[1].split(','); azs=[float(x) for x in a[2].split(',')]; dist=float(a[3]) if len(a)>3 else 4.2; zc=float(a[4]) if len(a)>4 else .95; lens=float(a[5]) if len(a)>5 else 60; px=int(a[6]) if len(a)>6 else 420
tx,ty=(float(q) for q in (a[7] if len(a)>7 else '0,0').split(',')); s=reset(); E=[]
for i,n in enumerate(names):
    c=append_collection(f"publish/F_{n}.blend",f"F_{n}"); e=bpy.data.objects.new('E'+n,None); s.collection.objects.link(e); E.append(c)
    for o in c.objects:
        if o.parent is None: o.parent=e; o.matrix_parent_inverse=Matrix.Identity(4)
for m in bpy.data.materials:
    if not m.node_tree: continue
    try: L=list(LS._lits(m)) or [(.2,.2,.2)]
    except Exception: L=[(.2,.2,.2)]
    b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None); col=L[0] if not(b and not b.inputs['Base Color'].is_linked) else tuple(b.inputs['Base Color'].default_value[:3]); m.diffuse_color=tuple(min(1,x*3.2+.03) for x in col)+(1,)
    if 'snow' in m.name.lower() and 'WORLD_snowcap' in m.name: m.diffuse_color=(.9,.92,.95,1)
s.frame_set(385); s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.show_shadows=True; s.display.render_aa='8'
bpy.ops.mesh.primitive_plane_add(size=30); g=S.mat('sn',(.30,.32,.35),.7); g.diffuse_color=(.42,.44,.47,1); bpy.context.object.data.materials.append(g)
s.render.resolution_x=px; s.render.resolution_y=int(px*1.12); s.view_settings.view_transform='Standard'; k=0; files=[]
from mathutils import Vector
for i,c in enumerate(E):
    for q in E:
        for o in q.objects: o.hide_render = q is not c
    for az in azs: t=math.radians(az); camera((tx+dist*math.cos(t),ty+dist*math.sin(t),zc+.10*dist),(tx,ty,zc),lens); f=f'tmp/POSE_w_{out}_{k:02d}.png'; s.render.filepath=P(f); bpy.ops.render.render(write_still=True); files.append(f); k+=1
print('SHEET',k)

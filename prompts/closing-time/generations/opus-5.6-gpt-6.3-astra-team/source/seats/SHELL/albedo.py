# measured albedo of my materials: flat swatch, white world, no exposure. blender shell.blend --python albedo.py
import bpy,sys,os,json; sys.path[:0]=[r"{{FOLDER}}/common",r"{{FOLDER}}/seats/SHELL"]
import numpy as np
exec(open(r"{{FOLDER}}/seats/SHELL/gpu.py").read())
N=["SHELL_peach","SHELL_peach_lo","SHELL_cream_lo","SHELL_rose_lo","SHELL_fascia","SHELL_tile_white","SHELL_stone2","SHELL_precast","SHELL_ctile","SHELL_oak","SHELL_terrazzo","SHELL_foodtile"]
s=bpy.context.scene; mats=[bpy.data.materials.get(n) for n in N]
for c in list(s.collection.children): s.collection.children.unlink(c)
w=bpy.data.worlds.new("W"); s.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=1
for i,m in enumerate(mats):
    x=12.0+i*2.2; z=0.0; v=[(x,-9.1,1.5),(x+2,-9.1,1.5),(x+2,-9.1,3.5),(x,-9.1,3.5)] if i not in (8,10,11) else [(x,-9.1,1.5),(x+2,-9.1,1.5),(x+2,-9.1,3.5),(x,-9.1,3.5)]
    me=bpy.data.meshes.new("s"); me.from_pydata(v,[],[(0,1,2,3)]); u=me.uv_layers.new(name="uv"); u.data.foreach_set("uv",[0,0,1,0,1,1,0,1]); a=me.attributes.new("rnd","FLOAT","FACE"); a.data[0].value=.5; me.materials.append(m); o=bpy.data.objects.new("s",me); s.collection.objects.link(o)
cd=bpy.data.cameras.new("c"); cd.type="ORTHO"; cd.ortho_scale=26.6; o=bpy.data.objects.new("c",cd); o.location=(25.1,-14,2.5); o.rotation_euler=(1.5708,0,0); s.collection.objects.link(o); s.camera=o
s.render.resolution_x,s.render.resolution_y=1330,110; s.view_settings.view_transform="Standard"; s.view_settings.look="None"; s.view_settings.exposure=0; s.cycles.samples=32; s.cycles.max_bounces=1; s.render.resolution_percentage=100; s.render.filepath=r"{{FOLDER}}/seats/SHELL/tests/albedo.png"; bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(s.render.filepath); p=np.array(im.pixels[:]).reshape(110,1330,4)[...,:3]
for i,n in enumerate(N): q=p[20:90,int(i*110)+12:int(i*110)+88]; print("ALB",n,[int(v*255) for v in q.mean((0,1))])

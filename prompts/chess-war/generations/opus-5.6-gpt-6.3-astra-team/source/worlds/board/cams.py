"""many cameras on one built scene: -- world outdir res spp frame  x,y,z,tx,ty,tz,lens[,roll] ..."""
import os, sys
if sys.platform == "win32":
    import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
HERE = r"{{FOLDER}}\worlds\board"; sys.path[:0] = [HERE, r"{{FOLDER}}\shared"]
import bpy, ramgate; ramgate.enter(); import bk_scene, look, gate
from mathutils import Vector
a = sys.argv[sys.argv.index("--")+1:]; W, out, res, spp, fr = a[0], a[1], int(a[2]), int(a[3]), int(a[4]); T = bk_scene.build(W); s = T["s"]; look.gpu(s); look.apply(s, W, spp, False); gate.refresh(W); s.render.resolution_percentage = round(res/10.8)
c = bpy.data.objects.new("try", bpy.data.cameras.new("try")); s.collection.objects.link(c); s.camera = c; c.data.sensor_width = 36; c.data.clip_end = 9000; c.data.clip_start = .05; s.frame_set(fr); look.frame_look(s, W, fr)
for i, q in enumerate(a[5:]):
    v = [float(x) for x in q.split(",")]; c.location = v[:3]; c.rotation_mode = "QUATERNION"; c.rotation_quaternion = gate.look_quat(Vector(v[3:6])-Vector(v[:3]), (0, 0, 1), v[7] if len(v) > 7 else 0); c.data.lens = v[6]; s.render.filepath = os.path.join(out, "c_%02d.png" % i); bpy.ops.render.render(write_still=True)
print("CAMS DONE", len(a)-5)

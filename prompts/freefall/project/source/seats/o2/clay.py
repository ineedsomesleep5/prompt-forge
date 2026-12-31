"""O2: quick grey look through O1's camera. blender -b --factory-startup -P clay.py -- outname f1 f2 ... [w=960]"""
import bpy, sys, time, json
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "common")]
import numpy as np, freefall_common as fc
from mathutils import Matrix
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; W = next((int(x[2:]) for x in a if x.startswith("w=")), 960); fs = [float(x) for x in a[1:] if "=" not in x]
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.02, .022, .03, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1
c = bpy.data.collections.new("CHANDELIER"); s.collection.children.link(c); import build
t0 = time.time(); build.build(s, c); print("build", time.time() - t0)
m = bpy.data.materials.new("clay"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.75, .75, .75, 1); b.inputs["Roughness"].default_value = .25
for k in ('O2_PARTS', 'O2_SHARD_PARTS'):
    for o in bpy.data.collections[k].objects:
        o.data.materials.clear(); o.data.materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=30); f = bpy.context.object; mf = bpy.data.materials.new("floor"); mf.use_nodes = True; mf.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.03, .03, .03, 1); f.data.materials.append(mf)
for n, loc, e, sz in (("key", (3.5, 6, 9), 1500, 1.), ("fill", (-6, -8, 5), 250, 3.)):
    l = bpy.data.lights.new(n, "AREA"); l.energy = e; l.size = sz; o = bpy.data.objects.new(n, l); s.collection.objects.link(o); o.location = loc; from mathutils import Vector; o.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
Z = np.load(H.parents[1] / "seats/o1/camera.npz"); cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); s.collection.objects.link(cam); s.camera = cam; cd.clip_start = .004; fr = Z["frame"]


def setc(sc, *_):
    f = sc.frame_current_final; i = int(np.argmin(abs(fr - f))); M = np.eye(4); M[:3, :3] = Z["rot"][i]; M[:3, 3] = Z["pos"][i]; cam.matrix_world = Matrix(M.tolist()); cd.lens = float(Z["lens"][i])


bpy.app.handlers.frame_change_pre.append(setc); fc.setup_render(s, samples=24, res=(W, W * 9 // 16)); s.cycles.max_bounces = 3; (H / "look").mkdir(exist_ok=True)
for f in fs:
    t0 = time.time(); s.frame_set(int(f)); e = H / "look" / ("%s_%04d.exr" % (out, f)); s.render.filepath = str(e); bpy.ops.render.render(write_still=True); fc.save_look_png(e, e.with_suffix(".png")); e.unlink(); print("FRAME", f, round(time.time() - t0, 2), "s", flush=True)

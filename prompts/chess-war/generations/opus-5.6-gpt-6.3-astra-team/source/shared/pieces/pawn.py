r"""THE PAWN. Owner: pawn. For everybody.
    import sys; sys.path[:0] = [r"{{FOLDER}}\shared", r"{{FOLDER}}\shared\pieces"]
    import pawn; ob = pawn.build("w", 0, "XX_pawn_w")      # side "w"/"b", lod 0 hero / 1 middle / 2 far
One joined mesh, base centred on the origin, stands on z = 0, height 0.55, base diameter 0.32 (king = 1.0). Scale the OBJECT.
Common foot and collar from army.py, slots 0 stone, 1 inlay, 2 inside. The object is linked to the scene collection.
pawn.data(lod) -> V, quads, tris, slots (numpy) of the bare turned shape, e.g. for cutting shards.
Test: blender -b --python shared/pieces/pawn.py -- test"""
import bpy, os, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"{{FOLDER}}\shared\pieces"
if os.path.dirname(HERE) not in sys.path: sys.path.insert(0, os.path.dirname(HERE))
import army
H, RB, NECK, HEAD = .55, .16, .0485, .0815

def profile(lod=0, fine=1.):
    p = army.base(RB, NECK, .318); p.line(NECK, .324)
    army.collar(p, .052, .0925); r, z = p.end                                                   # double collar with its inlaid ring
    p.curve(.0465, z+.004, .0440, z+.007, .0435, z+.011, n=8)                                   # short neck
    c = H-HEAD; r, z = p.end; a0 = math.degrees(math.atan2(-math.sqrt(HEAD**2-r*r), r)); p.arc(0, c, HEAD, HEAD, a0, 90, n=64 if lod == 0 else int(30*fine) if lod == 1 else int(9*fine))
    q = p.p[-1]; p.p[-1] = (0., H); return p
def data(lod=0): return army.lathe_data(profile(lod), lod)
def build(side="w", lod=0, name=None, seed=1, fine=1.):
    name = name or "PN_pawn_%s_%d" % (side, lod); p = profile(lod, fine)
    V, F, T, mi = army.lathe_data(p, lod, seg={0: 384, 1: int(88*fine), 2: int(20*fine)}[lod], step={0: .0034, 1: .02, 2: 9.}[lod])
    if lod < 2:
        R = RB; e = [(R, .175*R), (R, .175*R), (R, .035*R), (.952*R, .26*R), (.80*R, .60*R)]; army.chip(V, e, 30 if lod == 0 else 10, seed+(0 if side == "w" else 7), (.005, .022) if lod == 0 else (.012, .022))
        k = p.p; top = max((q for q in k if .32 < q[1] < .42), key=lambda q: q[0]); army.chip(V, [top, (top[0]*.985, top[1]+.003)], 12 if lod == 0 else 4, seed+40+(0 if side == "w" else 7), (.004, .011))
        V[:, 2] = np.maximum(V[:, 2], 0)
    return army.obj(name, army.mesh(name, V, [F, T], army.slots(side, lod), mi))

if __name__ == "__main__" and "test" in sys.argv:
    if sys.platform == "win32":
        import ctypes; _k = ctypes.windll.kernel32; _k.SetPriorityClass(_k.GetCurrentProcess(), 0x4000)
    OUT = r"{{FOLDER}}\worlds\pawn\tests"; os.makedirs(OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    import ramgate; ramgate.enter()
    obs = [build("w", 0, "w0"), build("b", 0, "b0"), build("w", 1, "w1"), build("b", 2, "b2")]
    for o, x, y in zip(obs, (-.2, .2, -.45, .45), (0, 0, .5, .5)): o.location = (x, y, 0); print(o.name, len(o.data.polygons), "faces", tuple(round(v, 4) for v in o.dimensions), [m.name for m in o.data.materials])
    bpy.ops.mesh.primitive_plane_add(size=20); g = bpy.context.object; m = bpy.data.materials.new("ground"); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.25, .16, .06, 1); b.inputs["Roughness"].default_value = .7; g.data.materials.append(m)
    w = bpy.data.worlds.new("w"); s.world = w
    if not w.node_tree: w.use_nodes = True
    n = w.node_tree.nodes; env = n.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(r"{{EARLIER_FILM_2}}\downloads\polyhaven\kloppenheim_06_puresky\2k\kloppenheim_06_puresky_2k.hdr"); w.node_tree.links.new(env.outputs[0], next(q for q in n if q.type == "BACKGROUND").inputs[0])
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.collection.objects.link(sun); sun.data.energy = 4; sun.data.angle = .01; sun.data.color = (1, .75, .45); sun.rotation_euler = (1.25, 0, -.9)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 50; cam.data.clip_start = .01
    from mathutils import Vector
    import look; look.gpu(s); s.cycles.samples = 64; s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.denoising_use_gpu = True; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    s.render.resolution_x, s.render.resolution_y = 1080, 1080; s.render.threads_mode = "FIXED"; s.render.threads = 8
    for k, p, t, l in (("all", (0, -2.1, .42), (0, 0, .27), 60), ("base", (-.2, -.62, .16), (-.18, 0, .06), 50), ("blackhead", (.05, -.60, .5), (.2, 0, .40), 50)):
        cam.location = p; cam.rotation_euler = (Vector(t)-Vector(p)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = l; s.render.filepath = os.path.join(OUT, "piece_%s.png" % k); bpy.ops.render.render(write_still=True); print("WROTE", s.render.filepath)

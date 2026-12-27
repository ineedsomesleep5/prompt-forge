"""one-off: volumetric smoke puffs as an atlas (4 variants x 16 ages, 8 x 8 tiles), lit from six sides -> tex/puff_0.exr (RGB = light from +x +y +z(lens), A), puff_1.exr (-x -y -z, A), puff_2.exr (R = own fire). args: pass size spp"""
import bpy, sys, os, math, time
HERE = r"{{FOLDER}}\worlds\pawn"; sys.path[:0] = [HERE, r"{{FOLDER}}\shared"]
import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
import ramgate; ramgate.enter(); import look
from mathutils import Vector
from pn_nodes import NT
PS, W, SPP = (int(x) for x in sys.argv[sys.argv.index("--")+1:][:3]); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; look.gpu(s)
m = bpy.data.materials.new("puff"); m.use_nodes = True; m.node_tree.nodes.clear(); t = NT(m.node_tree); out = t.n("ShaderNodeOutputMaterial"); P = t.n("ShaderNodeTexCoord").outputs["Object"]; lx, ly, _ = t.sep(t.n("ShaderNodeObjectInfo").outputs["Location"]); idx = t.m("ADD", t.m("FLOOR", t.m("DIVIDE", lx, 2.)), t.m("MULTIPLY", t.m("FLOOR", t.m("DIVIDE", ly, 2.)), 8.)); var = t.m("FLOOR", t.m("DIVIDE", idx, 16.)); a = t.m("DIVIDE", t.m("SUBTRACT", idx, t.m("MULTIPLY", var, 16.)), 15.)
R = t.mix(t.m("POWER", a, .5), .44, .66); q = t.v("ADD", t.v("SCALE", P, scale=t.m("DIVIDE", .55, R)), t.xyz(t.m("MULTIPLY", var, 17.3), t.m("MULTIPLY", var, 5.1), t.m("MULTIPLY", a, .55)))
w = t.v("SUBTRACT", t.n("ShaderNodeTexNoise", {"Vector": q, "Scale": 1.7, "Detail": 2.}, 1), (.5, .5, .5)); q2 = t.v("ADD", q, t.v("SCALE", w, scale=.35)); r = t.v("LENGTH", t.v("ADD", P, t.v("SCALE", w, scale=.62)))
bil = t.n("ShaderNodeTexVoronoi", {"Vector": q2, "Scale": 3.3, "Detail": 3., "Roughness": .5, "Lacunarity": 2.2}, 0, feature="F1", normalize=True); n = t.n("ShaderNodeTexNoise", {"Vector": q2, "Scale": 3., "Detail": 8., "Roughness": .60}, 0)
d = t.m("ADD", t.m("SUBTRACT", R, r), t.m("ADD", t.m("MULTIPLY", t.m("SUBTRACT", .36, bil), .55), t.m("MULTIPLY", t.m("SUBTRACT", n, .5), t.mix(a, .42, .95)))); x, y, z = t.sep(P); box = t.rng(t.m("MAXIMUM", t.m("MAXIMUM", t.m("ABSOLUTE", x), t.m("ABSOLUTE", y)), t.m("ABSOLUTE", z)), .985, .86, smooth=True)
den = t.m("MULTIPLY", t.m("MULTIPLY", t.rng(d, 0., t.mix(a, .06, .24), smooth=True), t.mix(t.m("POWER", a, .6), 42., 6.5)), box)
hot = t.m("MULTIPLY", t.rng(t.m("ADD", d, t.m("MULTIPLY", t.m("SUBTRACT", n, .5), .5)), .05, .42), den)
v = t.n("ShaderNodeVolumePrincipled", {"Density": den, "Color": (.95, .95, .95, 1) if PS < 2 else (.25, .25, .25, 1), "Anisotropy": .15, "Emission Color": (1, 0, 0, 1), "Emission Strength": t.m("MULTIPLY", hot, 1.) if PS == 2 else 0.}); t.link(v.outputs[0], out.inputs["Volume"])
bpy.ops.mesh.primitive_cube_add(size=2.); o = bpy.context.object; o.data.materials.append(m)
for i in range(64):
    k = o if i == 0 else o.copy()
    if i: s.collection.objects.link(k)
    k.location = (i % 8*2+1, i//8*2+1, -i*2.4)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; cam.location = (8, 8, 5); cam.data.type = "ORTHO"; cam.data.ortho_scale = 16; cam.data.clip_end = 400
if PS < 2:
    for ax, c in (((1, 0, 0), (1, 0, 0)), ((0, 1, 0), (0, 1, 0)), ((0, 0, 1), (0, 0, 1))):
        l = bpy.data.lights.new("s", "SUN"); l.color = c; l.energy = math.pi; l.angle = .15; q = bpy.data.objects.new("s", l); q.rotation_euler = (Vector(ax)*(1 if PS == 0 else -1)).to_track_quat("Z", "Y").to_euler(); s.collection.objects.link(q)
cy = s.cycles; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_use_gpu = True; cy.volume_bounces = 3; cy.max_bounces = 4; cy.volume_max_steps = 256
if hasattr(cy, "volume_biased"): cy.volume_biased = False
r_ = s.render; r_.resolution_x = r_.resolution_y = W; r_.film_transparent = True; r_.threads_mode = "FIXED"; r_.threads = 8; i = r_.image_settings; i.file_format = "OPEN_EXR"; i.color_mode = "RGBA"; i.color_depth = "16"; r_.filepath = os.path.join(HERE, "tex", "puff%s_%d.exr" % ("" if W > 1500 else "_t", PS)); T = time.time(); bpy.ops.render.render(write_still=True); print("PUFF %d in %.0fs" % (PS, time.time()-T), flush=True)
import numpy as np
im = bpy.data.images.load(r_.filepath); p = np.empty(W*W*4, np.float32); im.pixels.foreach_get(p); p = p.reshape(W, W, 4); print("PUFF mean", p.reshape(-1, 4).mean(0), "p99", np.percentile(p.reshape(-1, 4), 99, 0)); e = p.copy(); e[..., 3] = 1; e[..., :3] = np.clip(e[..., :3], 0, 1)**.45; o = bpy.data.images.new("prev", W, W); o.pixels.foreach_set(e.ravel()); o.filepath_raw = os.path.join(HERE, "tests", "puff_%d.png" % PS); o.file_format = "PNG"; o.save()

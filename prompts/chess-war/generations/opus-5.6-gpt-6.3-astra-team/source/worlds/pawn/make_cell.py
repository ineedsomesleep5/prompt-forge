"""one-off: a real volumetric supercell, rendered once as a panorama (upper half only) -> tex/cell_<w>.exr : R = sun light, G = sky light, B = coverage (alpha), each lit separately.
args: width-of-360-degrees spp lon0 lon1 (degrees, 0 = +x, 90 = +y; band 0..54 degrees high)"""
import bpy, sys, os, math, time
HERE = r"{{FOLDER}}\worlds\pawn"; sys.path[:0] = [HERE, r"{{FOLDER}}\shared"]
import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
import ramgate; ramgate.enter(); import look
from mathutils import Vector
from pn_nodes import NT
import pn_sky
W360, SPP, L0, L1 = (int(x) for x in sys.argv[sys.argv.index("--")+1:][:4]); W = int(W360*(L1-L0)/360); HH = int(W360*54/360); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; look.gpu(s)
AX = (1.6, 3.1)                                                      # km: the storm turns over the black army, behind its king
m = bpy.data.materials.new("cell"); m.use_nodes = True; m.node_tree.nodes.clear(); t = NT(m.node_tree); out = t.n("ShaderNodeOutputMaterial")
p = t.n("ShaderNodeNewGeometry").outputs["Position"]; q = t.v("SUBTRACT", p, (AX[0], AX[1], 0)); x, y, z = t.sep(q); r = t.m("SQRT", t.m("ADD", t.m("MULTIPLY", x, x), t.m("MULTIPLY", y, y)))
ang = t.m("ADD", t.m("MULTIPLY", t.m("LOGARITHM", t.m("ADD", r, .55), 2.718), 1.75), t.m("MULTIPLY", z, .25)); sw = t.n("ShaderNodeVectorRotate", {"Vector": q, "Angle": ang}, 0, rotation_type="Z_AXIS"); sx, sy, _ = t.sep(sw)
warp = t.v("SUBTRACT", t.n("ShaderNodeTexNoise", {"Vector": t.xyz(sx, sy, z), "Scale": .8, "Detail": 2.}, 1), (.5, .5, .5)); P1 = t.v("ADD", t.xyz(sx, sy, t.m("MULTIPLY", z, 1.5)), t.v("SCALE", warp, scale=.8))
arms = t.n("ShaderNodeTexNoise", {"Vector": t.v("MULTIPLY", P1, (.62, .62, .35)), "Scale": 1., "Detail": 3., "Roughness": .5}, 0); f1 = t.n("ShaderNodeTexNoise", {"Vector": P1, "Scale": 1.7, "Detail": 7., "Roughness": .60}, 0); bil = t.n("ShaderNodeTexVoronoi", {"Vector": P1, "Scale": 2.6, "Detail": 3., "Roughness": .55}, 0, feature="F1", normalize=True)
lam = t.m("SINE", t.m("ADD", t.m("MULTIPLY", z, 15.), t.m("ADD", t.m("MULTIPLY", r, 1.3), t.m("MULTIPLY", arms, 7.))))                # stacked plates, like a turned bowl
bowl = t.m("ADD", .62, t.m("MULTIPLY", t.m("POWER", t.m("DIVIDE", r, 3.4), 1.35), .95)); deck = t.m("ADD", 1.75, t.m("MULTIPLY", t.rng(r, 3., 22.), 1.6)); base = t.m("SMOOTH_MIN", bowl, deck, .35)
n = t.m("ADD", t.m("MULTIPLY", t.m("SUBTRACT", f1, .5), 1.25), t.m("ADD", t.m("MULTIPLY", t.m("SUBTRACT", arms, .5), 1.7), t.m("MULTIPLY", t.m("SUBTRACT", .5, bil), .42)))
d = t.m("ADD", t.m("SUBTRACT", z, base), t.m("ADD", t.m("MULTIPLY", n, .80), t.m("MULTIPLY", lam, t.m("MULTIPLY", t.rng(r, 7., 2.), .13)))); top = t.rng(t.m("SUBTRACT", z, base), 1.3, .7); den = t.m("MULTIPLY", t.m("MULTIPLY", t.rng(d, .0, .07), top), 26.)
v = t.n("ShaderNodeVolumePrincipled", {"Density": den, "Color": (.93, .93, .93, 1), "Anisotropy": .25}); t.link(v.outputs[0], out.inputs["Volume"])
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=17, depth=3.6, location=(0, 0, 2.25)); o = bpy.context.object; o.data.materials.append(m)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; cam.location = (0, 0, .01); cam.rotation_euler = (math.pi/2, 0, -math.pi/2); c = cam.data; c.type = "PANO"; cc = c if hasattr(c, "panorama_type") else c.cycles; cc.panorama_type = "EQUIRECTANGULAR"; c.clip_end = 200
cc.latitude_min, cc.latitude_max = 0., math.radians(54); cc.longitude_min, cc.longitude_max = -math.radians(L1), -math.radians(L0)
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.collection.objects.link(sun); sun.rotation_euler = Vector((pn_sky.SUN[0], pn_sky.SUN[1], -.045)).to_track_quat("Z", "Y").to_euler(); sun.data.angle = .05; sun.data.color = (1, 0, 0); sun.data.energy = 9.     # red = sun, from just above the horizon under the deck
bg.inputs[0].default_value = (0, 1, 0, 1); bg.inputs[1].default_value = 1.; 
bol = bpy.data.objects.new("bolt", bpy.data.lights.new("bolt", "POINT")); s.collection.objects.link(bol); bol.location = (.4, 6.4, 1.15); bol.data.color = (0, 0, 1); bol.data.energy = 900; bol.data.shadow_soft_size = .25                                                                       # blue = lightning inside the cloud
b2 = bol.copy(); b2.data = bol.data.copy(); s.collection.objects.link(b2); b2.location = (5.8, 2.6, 1.0)
cy = s.cycles; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_use_gpu = True; cy.volume_bounces = 3; cy.max_bounces = 4; cy.volume_step_rate = 1.; cy.volume_max_steps = 256
if hasattr(cy, "volume_biased"): cy.volume_biased = False
r_ = s.render; r_.resolution_x, r_.resolution_y = W, HH; r_.film_transparent = True; r_.threads_mode = "FIXED"; r_.threads = 8; i = r_.image_settings; i.file_format = "OPEN_EXR"; i.color_mode = "RGBA"; i.color_depth = "16"; r_.filepath = os.path.join(HERE, "tex", "cell_%d_%d_%d.exr" % (W360, L0, L1)); T = time.time(); bpy.ops.render.render(write_still=True); print("CELL %d in %.0fs" % (W, time.time()-T), flush=True)
import numpy as np
im = bpy.data.images.load(r_.filepath); a = np.empty(W*(HH)*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(HH, W, 4); print("CELL means", a.reshape(-1, 4).mean(0), "p50", np.percentile(a.reshape(-1, 4), 50, 0), "p99", np.percentile(a.reshape(-1, 4), 99, 0))
g = np.ones_like(a); R, G_, B, A = [a[..., i] for i in range(4)]; R, G_, B = [v/np.maximum(A, .02) for v in (R, G_, B)]; z = np.linspace(0, 1, HH)[:, None]; gold = np.exp(-z/.085); k = np.clip(G_/.75, 0, 1.6)**2.2
C_ = R[..., None]*np.array([1.5, .72, .24])+k[..., None]*np.array([.030, .023, .055])+B[..., None]*np.array([1.2, 1.1, 2.4]); g[..., :3] = C_*A[..., None]+(1-A[..., None])*(gold[..., None]*np.array([1.1, .52, .17])+np.array([.05, .03, .06])); print("R p50/p99", np.percentile(R, [50, 99]), "G", np.percentile(G_, [5, 50, 99]))
o = bpy.data.images.new("prev", W, HH); o.pixels.foreach_set(np.clip(g/(g+.6)*1.3, 0, 1)**np.array([.6, .6, .6, 1.], np.float32).astype(np.float32).ravel()[None, None] if False else np.concatenate([np.clip(g[..., :3]/(g[..., :3]+.35)*1.3, 0, 1)**.6, g[..., 3:]], -1).astype(np.float32).ravel()); o.filepath_raw = os.path.join(HERE, "tests", "cell.png"); o.file_format = "PNG"; o.save()

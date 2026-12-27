"""ROOK world: the whole scene. Owner: rook."""
import os, sys
if sys.platform == "win32":
    import ctypes; _k = ctypes.windll.kernel32; _k.SetPriorityClass(_k.GetCurrentProcess(), 0x4000)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, r"{{FOLDER}}\shared", r"{{FOLDER}}\shared\pieces"]
import ramgate
if "--world" not in sys.argv and __name__ == "__main__" and not os.environ.get("RK_INRUN"): ramgate.enter(heavy=False)
import bpy, time; T0 = time.time()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
import look, gate
from rk_lib import *
import rk_fort, rk_sand, rk_horse, rk_dust
def step(n): print("BUILD %-10s %.1fs" % (n, time.time()-T0), flush=True)
s = bpy.context.scene; cd = bpy.data.cameras.new("RK_cam"); cam = obj("RK_cam", cd); s.camera = cam; cd.sensor_width = 36; cd.clip_start = .25; cd.clip_end = 9000; gate.bake_camera(cam, pose, FIRST-2, X); step("camera")
world(s); sun(); c = col("RK_set")
sand = rk_sand.terrain(cam, c); step("sand")
fort = rk_fort.build(cam, c); step("fort")
rk_sand.wave(cam, c, fort); rk_sand.spray(cam, c, fort); rk_sand.blast(cam, c); rk_sand.spray_veils(cam, c, fort); rk_sand.blast_veils(cam, c); rk_sand.air(cam, c); rk_fort.banners(c, fort); rk_fort.birds(c); rk_fort.avenue(c); rk_fort.puffs(cam, c); step("wave")
rk_horse.horse(cam, c); rk_horse.pour(cam, c); rk_horse.sheets(cam, c); rk_horse.burst(cam, c); step("horse"); rk_dust.all_(cam); step("dust")
# light inside the well: one lamp in every chamber between the ceilings (it floods through when they open), one warm one below
def lamp(nm, loc, en, cl, r, a_, b_, par=None):
    l = bpy.data.lights.new(nm, "POINT"); l.color = cl; l.shadow_soft_size = r; lo = obj(nm, l, c, par); lo.visible_camera = False; lo.visible_glossy = False; lo.location = loc; visible(lo, a_, b_)
    for f, v in en: l.energy = v; l.keyframe_insert("energy", frame=f)
    return lo
for i, (z, t0, ud) in enumerate(rk_fort.LEVELS): lamp("RK_well%d" % i, (4.5*(-1)**i, 5, z+7), [(t0-22, 0), (t0-12, 4800), (792, 4800)], ((1., .80, .52), (.80, .90, 1.))[i % 2], 1.6, max(FIRST, t0-22), 792, fort)
lamp("RK_well_in", (3, -4, 44), [(FIRST, 5200), (750, 5200)], (1., .80, .52), 1.5, FIRST, 756, fort)
wl = bpy.data.objects["RK_well_in"]; wr = lamp("RK_well_riders", (3, -4, 44), [(FIRST, 900), (750, 900)], (1., .84, .60), 2.5, FIRST, 756, fort); ex, inc = bpy.data.collections.new("RK_link_not"), bpy.data.collections.new("RK_link_only")
for q in [x for x in bpy.data.objects if x.name.startswith(("RK_ride_", "RK_disc_"))]: ex.objects.link(q); inc.objects.link(q)
for ch in ex.collection_objects: ch.light_linking.link_state = "EXCLUDE"
wl.light_linking.receiver_collection = ex; wr.light_linking.receiver_collection = inc
lamp("RK_flash", (-14, -22, 52), [(HIT-1, 0), (HIT, 3e5), (HIT+3, 1.6e5), (HIT+14, 0)], (1., .30, .06), 5., HIT-1, HIT+16)
# golden light of the core: a string of lamps on the axis of the thrown castle
for i, sp in enumerate((-22, 30, 80, 130, 180)):
    lo = lamp("RK_core%d" % i, (0, 0, 0), [(HIT+3, 0), (HIT+14, 3.0e4), (SNAP-8, 3.0e4), (SNAP+3, 0)], (1., .92, .80), 3., HIT+3, SNAP+3)
    l_ = lo.data; l_.use_nodes = True; nt_ = l_.node_tree; em_ = next(n for n in nt_.nodes if n.type == "EMISSION"); fo_ = nt_.nodes.new("ShaderNodeLightFalloff"); fo_.inputs["Strength"].default_value = 1.; fo_.inputs["Smooth"].default_value = 450.; nt_.links.new(fo_.outputs["Quadratic"], em_.inputs["Strength"])      # no burnt stones right beside a lamp
    for f in range(HIT+3, SNAP+4): lo.location = axis_point(f, sp*(.3+.7*spread(f))); lo.keyframe_insert("location", frame=f)
root, win, rim = gate.add_gate(X, tuple(C6+Vector((0, 0, .12))), GSIZE, normal=(0, 0, 1), up=(1, 0, 0), rim="gold", rim_width=.022, rim_depth=.02, cam=cam)
visible(rim, GATE-6, X+5)

look.apply(s, "rook"); s.frame_set(691); step("done")
if "--world" not in sys.argv:
    out_ = os.path.join(HERE, sys.argv[sys.argv.index("--")+1] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--")+1 else "rook_dev.blend"); bad = look.pack() if hasattr(look, "pack") else []; bpy.ops.wm.save_as_mainfile(filepath=out_, compress=False); print("SAVED", out_, round(os.path.getsize(out_)/1e6), "MB", bad, flush=True)

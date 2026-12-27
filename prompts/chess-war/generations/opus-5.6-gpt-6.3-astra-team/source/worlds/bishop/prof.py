"""what costs time in my world: prof.py <frames> <pct> <spp>   (through the queue only)"""
import sys, os, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "shared"), os.path.join(HERE, "..", "..", "shared", "pieces")]
import ramgate; ramgate.enter()
import bpy, look
a = sys.argv[sys.argv.index("--")+1:]; fr = [int(x) for x in a[0].split(",")]; pct, spp = int(a[1]), int(a[2])
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "bishop_dev.blend")); s = bpy.context.scene; look.gpu(s); look.apply(s, "bishop", spp, True); s.render.resolution_percentage = pct; c = s.cycles
S0 = bpy.data.materials["BP_shaft"]; FAR = S0.copy(); FAR.name = "BP_shaft_far"
def pr(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
pr(FAR).inputs["Transmission Weight"].default_value = 0.
print("LIGHTS", len([o for o in s.objects if o.type == "LIGHT"]), "OBJECTS", len(s.objects), "MARBLE", [m.name for m in bpy.data.materials if "marble" in m.name], flush=True)
class V:
    def base(on): pass
    def spp1(on): c.samples = 1 if on else spp
    def fartrans(on): bpy.data.meshes["BP_tfar"].materials[0] = FAR if on else S0
    def notrans(on): pr(S0).inputs["Transmission Weight"].default_value = 0. if on else .93
    def nosss(on):
        for m in bpy.data.materials:
            if "ARMY_marble_0" in m.name:
                i = pr(m).inputs["Subsurface Weight"]
                if on and i.is_linked: V.l = i.links[0].from_socket; m.node_tree.links.remove(i.links[0]); i.default_value = 0.
                elif not on and not i.is_linked: m.node_tree.links.new(V.l, i)
    def air(on):
        for n in ("BP_mist", "BP_halo", "BP_sheet", "BP_motes"): bpy.data.objects[n].visible_camera = not on
    def bounce(on): c.transmission_bounces, c.max_bounces, c.transparent_max_bounces = (4, 7, 24) if on else V.b
    V_ = None
V.b = (c.transmission_bounces, c.max_bounces, c.transparent_max_bounces)
for f in (1040, 1103, 1120, 1150):
    s.frame_set(f-1); t = time.time(); s.frame_set(f); t1 = time.time()-t; L = sorted(((m.execution_time, o.name) for o in s.objects if not o.hide_viewport for m in o.modifiers), reverse=True)[:7]
    c.samples = 1; t = time.time(); s.render.filepath = os.path.join(HERE, "tests", "prof", "x.png"); bpy.ops.render.render(write_still=True); print("EVAL %d frame_set %.2f s, render with 1 sample %.2f s | %s" % (f, t1, time.time()-t, ", ".join("%s %.2f" % (n, e) for e, n in L)), flush=True); c.samples = spp
for f in fr:
    s.frame_set(f)
    for k in ("base", "spp1", "fartrans", "notrans", "nosss", "air", "bounce", "base"):
        fn = V.__dict__[k]; fn(True); t = time.time(); s.render.filepath = os.path.join(HERE, "tests", "prof", "%d_%s.png" % (f, k)); bpy.ops.render.render(write_still=True); print("PROF %d %-9s %.1f s" % (f, k, time.time()-t), flush=True); fn(False)

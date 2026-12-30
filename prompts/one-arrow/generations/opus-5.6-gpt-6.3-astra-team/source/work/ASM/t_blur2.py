"""which part makes the samples expensive? locked section, 50 %, 24 spp fixed: hide one group at a time.   T_R01.blend --python work/ASM/t_ab.py -- R01 60 [group,group]"""
import bpy, sys, os, json, time, re, collections
ROOT = os.getcwd(); sys.path[:0] = [ROOT + "/render", ROOT + "/tools", ROOT + "/core"]; import finalset, farm, qlock
a = sys.argv[sys.argv.index("--") + 1:]; sec, f = a[0], int(a[1]); pick = a[2].split(",") if len(a) > 2 else None; s = bpy.context.scene; r = s.render; c = s.cycles; finalset.apply(s, {**farm.table(sec, {}), "samples": 24}); r.resolution_percentage = 50; c.use_adaptive_sampling = False; r.image_settings.color_depth = "16"
O = [o for o in s.objects if not o.hide_render]; T = collections.Counter(o.type for o in O); print("OBJ", dict(T)); print("CURVES", [(o.name, len(o.data.curves), len(o.data.points)) for o in O if o.type == "CURVES"]); held = qlock.lease(45); print("GPU alone", len(held), flush=True)
mats = [m for m in bpy.data.materials if m.node_tree]; L = [o for o in O if o.type == "LIGHT"]; print("LIGHTS", len(L), [o.name for o in L][:60])
sss = [n for m in mats for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED" and (n.inputs["Subsurface Weight"].is_linked or n.inputs["Subsurface Weight"].default_value > 0)]; print("SSS", sorted({m.name for m in mats for n in m.node_tree.nodes if n in sss})[:40])
bv = [m.name for m in mats if any(n.type in ("BEVEL", "AMBIENT_OCCLUSION") for n in m.node_tree.nodes)] + [g.name for g in bpy.data.node_groups if any(n.type in ("BEVEL", "AMBIENT_OCCLUSION") for n in g.nodes)]; print("BEVEL/AO", bv[:30])
G = {"hair": r"HAIR|mane|yak|CURVE", "breath": r"BREATH|breath|steam|STEAM|FOG|haze|Haze", "mail": r"SLEEVES.*(mail|stitch|ring|link)", "crystal": r"CRYST|SNOWCAP|frost|powder", "snow": r"WORLD_snow|SNOW", "trees": r"WT_", "army": r"ARMY", "fire": r"^FIRE", "arrow": r"^ARROW", "bow": r"^BOW", "ground": r"^W[GF]_|^WORLD_G"}
rows = []
def one(tag):
    s.frame_set(f); r.filepath = ROOT + f"/work/ASM/cost/ab_{tag}.exr"; t = time.time(); print("== START", tag, flush=True); bpy.ops.render.render(write_still=False); print("== END", tag, round(time.time() - t, 1), flush=True)
def hid(tag, L):
    if pick and tag not in pick: return
    for o in L: o.hide_render = True
    print("HIDE", tag, len(L), [o.name for o in L][:5]); one("no_" + tag)
    for o in L: o.hide_render = False
def setv(tag, o, k, v):
    if pick and tag not in pick: return
    old = getattr(o, k); setattr(o, k, v); one(tag); setattr(o, k, old)
s.cycles_curves.shape = "THICK_LINEAR"

import numpy as np
dg = bpy.context.evaluated_depsgraph_get()
def left():
    d = bpy.context.evaluated_depsgraph_get(); C = collections.Counter()
    for i in d.object_instances:
        o = i.object.original
        if o.type in ("MESH","CURVES","CURVE","VOLUME","POINTCLOUD","LIGHT","EMPTY","FONT","META") and o.cycles.use_motion_blur: C[(o.type, o.name, i.is_instance)] += 1
    return C
C = left(); print("LEFT before", len(C), sum(C.values()))
for o in bpy.data.objects:
    if o.library is None or o.is_library_indirect or True:
        try: o.cycles.use_motion_blur = False
        except Exception as e: print("CANNOT", o.name, e)
s.frame_set(f - 1); C = left(); print("LEFT after", len(C), sum(C.values())); [print("  LEFT", k, v) for k, v in C.most_common(20)]
one("cold"); one("alloff")
cam = s.camera; print("CAM", cam.name, cam.parent, [c_.type for c_ in cam.constraints], cam.cycles.use_motion_blur if hasattr(cam, "cycles") else None, "shutter", r.motion_blur_shutter, r.motion_blur_position)
s.frame_set(f); M = cam.matrix_world.copy(); cd = cam.data.copy(); cd.animation_data_clear(); c2 = bpy.data.objects.new("still", cd); s.collection.objects.link(c2); c2.matrix_world = M; s.camera = c2; one("camstill"); one("camstill2")
s.camera = cam; pass
r.motion_blur_shutter = .01; one("shutter001"); r.use_motion_blur = False; one("nomb"); one("nomb2"); qlock.unlease(held)

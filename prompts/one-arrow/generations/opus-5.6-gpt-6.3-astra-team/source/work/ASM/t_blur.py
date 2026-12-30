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
B = [o for o in O if o.type in ("MESH", "CURVES") and o.cycles.use_motion_blur]; dg = bpy.context.evaluated_depsgraph_get(); import numpy as np
def snap(fr):
    s.frame_set(int(fr), subframe=fr - int(fr)); d = bpy.context.evaluated_depsgraph_get(); r_ = {}
    for o in B:
        e = o.evaluated_get(d); g = e.data; a_ = g.attributes.get("position") if hasattr(g, "attributes") else None; n = len(a_.data) if a_ else 0
        if n: v = np.empty(n * 3, "f4"); a_.data.foreach_get("vector", v); v = v.reshape(-1, 3)[:: max(1, n // 2000)].copy()
        else: v = None
        r_[o.name] = (np.array(e.matrix_world), v, n)
    return r_
A_, Z_ = snap(f - .2), snap(f + .2); mv = []
for o in B:
    (m0, v0, n0), (m1, v1, n1) = A_[o.name], Z_[o.name]; tr = float(np.abs(m1 - m0).max()); de = -1. if v0 is None or v1 is None else 9. if n0 != n1 else float(np.linalg.norm(v1 - v0, axis=1).max()); mv.append((o, tr, de, n0))
print("BLUR objects", len(B)); [print(f"  {o.name:34s} transform {tr:.4f}  deform {de:.4f}  points {n}  deformflag {o.cycles.use_deform_motion} steps {o.cycles.motion_steps}") for o, tr, de, n in sorted(mv, key=lambda x: -x[3])[:45]]
W = {"hair": r"HAIR", "cloth": r"CLOTH", "armour": r"CUIRASS|SLEEVES|LEGS|KABUTO|MASK|HANDS|KATANA|SAYA", "breath": r"breath", "bow_arrow": r"BOW|string|ARROW", "snow": r"WORLD", "fire": r"FIRE", "army": r"ARMY"}
one("cold"); one("all")
def off(tag, L):
    for o in L: o.cycles.use_motion_blur = False; o.update_tag(refresh={"OBJECT", "DATA"}) if o.type == "MESH" else o.update_tag()
    print("BLUROFF", tag, len(L), flush=True); one("still_" + tag)
for k, v in W.items(): off(k, [o for o in B if re.search(v, o.name) and o.cycles.use_motion_blur])       # cumulative: one group after the other loses its own blur
off("rest", [o for o in B if o.cycles.use_motion_blur]); qlock.unlease(held)

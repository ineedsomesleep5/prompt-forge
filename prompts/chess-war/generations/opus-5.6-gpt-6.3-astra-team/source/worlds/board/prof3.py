"""what costs time: -- world frame ...   groups of things are taken away one by one. 50 % size, 96 samples"""
import os, sys, time, ctypes
k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
HERE = r"{{FOLDER}}\worlds\board"; sys.path[:0] = [HERE, r"{{FOLDER}}\shared"]
import bpy, ramgate; ramgate.enter(); a = [x for x in sys.argv[sys.argv.index("--")+1:] if x != "--"]; W = a[0]
import bk_scene, look, gate; T = bk_scene.build(W); s = T["s"]; look.gpu(s); gate.refresh(W); obs = list(s.objects)
G = dict(full=(), skin=("BD_cv", "BD_cn"), skinhead=("BD_cv_h", "BD_cn_h", "BD_cv_t", "BD_cn_t"), mist=("BD_mist", "BD_drift"), weather=("BD_weather", "BD_lid"), plume=("BD_plume", "BD_bangball", "KG_column", "KG_wake", "KG_ring", "KG_fireball", "BD_ring"), pieces=("BD_w", "BD_b", "KG_w", "KG_b"), slabs=("BD_slab",), full2=())
if W == "board":
    for nm, ks in (("glass_AG", "AG"), ("water_OL", "OL"), ("city_N", "N"), ("plants", "JPCWT"), ("rockVBSD", "VBSD")): G[nm] = tuple(o.name for q, o in T["slabs"].items() if bk_scene.code(q) in ks)
    G["fx"] = ("BD_erupt", "BD_bang", "BD_clods", "BD_slam", "BD_ans", "BD_sparks", "BD_birds")
for f in a[1:]:
    s.frame_set(int(f)); look.apply(s, W, 96, True); s.render.resolution_percentage = 50
    for nm in ["warm"]+list(G):
        hid = [o for o in obs if G.get(nm) and o.name.startswith(G[nm]) and not o.hide_render]; act = {o: (o.animation_data.action if o.animation_data else None) for o in hid}
        for o in hid:
            if act[o]: o.animation_data.action = None
            o.hide_render = True
        s.render.filepath = os.path.join(HERE, "tests", "prof", "%s%s_%s.png" % (W[0], f, nm)); t = time.time(); bpy.ops.render.render(write_still=True); print("PROF %s f%s without %-9s (%4d) %.1fs" % (W, f, nm, len(hid), time.time()-t), flush=True)
        for o in hid:
            o.hide_render = False
            if act[o]: o.animation_data.action = act[o]
if W == "board":
    os.makedirs(os.path.join(HERE, "tests", "m3"), exist_ok=True)
    for f, r, sp in ((1, 100, 64), (12, 50, 48), (24, 50, 48)):
        s.frame_set(f); look.apply(s, W, sp, r == 100); s.render.resolution_percentage = r; look.frame_look(s, W, f); s.render.filepath = os.path.join(HERE, "tests", "m3", "b_%04d.png" % f); t = time.time(); bpy.ops.render.render(write_still=True); print("PROF pic %d %d%% %.1fs" % (f, r, time.time()-t), flush=True)
print("PROF DONE")

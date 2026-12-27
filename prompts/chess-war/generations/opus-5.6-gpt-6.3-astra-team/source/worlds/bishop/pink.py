"""which light makes the floor pink: pink.py <frames>  -> tests/pink_<frame>.png strips + mean colours of the front floor (linear)   (through the queue only)"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "shared"), os.path.join(HERE, "..", "..", "shared", "pieces")]
import ramgate; ramgate.enter()
import bpy, look, numpy as np
fr = [int(x) for x in sys.argv[sys.argv.index("--")+1].split(",")]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "bishop_dev.blend")); s = bpy.context.scene; look.gpu(s); look.apply(s, "bishop", 24, True); s.render.resolution_percentage = 30
O = s.objects; L = {o.name: o for o in O if o.type == "LIGHT"}
def lum(p):
    im = bpy.data.images.load(p); a = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], 4); bpy.data.images.remove(im); h, w = a.shape[:2]; q = a[int(h*.03):int(h*.16), int(w*.05):int(w*.55), :3]; q = q.reshape(-1, 3); q = q[q.sum(1) > np.percentile(q.sum(1), 60)]; return q.mean(0).round(3)
def vis(names, v):
    for n in names: O[n].visible_diffuse = v; O[n].visible_glossy = v
V = [("base", None, None), ("no_lavalight", lambda: [setattr(L[n], "hide_render", True) for n in ("BP_lavalight", "BP_lavalight2")], lambda: [setattr(L[n], "hide_render", False) for n in ("BP_lavalight", "BP_lavalight2")]),
     ("no_lava_gi", lambda: vis([n for n in ("BP_lava", "BP_pool", "BP_drops") if n in O], False), lambda: vis([n for n in ("BP_lava", "BP_pool", "BP_drops") if n in O], True))]
V += [("only_"+n, (lambda n=n: [setattr(l, "hide_render", k != n) for k, l in L.items()]), (lambda: [setattr(l, "hide_render", False) for l in L.values()])) for n in ("BP_lavalight", "BP_cutlight", "BP_moon", "BP_warm")]+[("no_lamps", lambda: [setattr(l, "hide_render", True) for l in L.values()], lambda: [setattr(l, "hide_render", False) for l in L.values()])]
V.append(("only_glow", lambda: [vis([n for n in ("BP_lava", "BP_pool", "BP_drops") if n in O], False)]+[setattr(l, "hide_render", True) for l in L.values()], lambda: [vis([n for n in ("BP_lava", "BP_pool", "BP_drops") if n in O], True)]+[setattr(l, "hide_render", False) for l in L.values()]))
for f in fr:
    s.frame_set(f)
    for k, a, b in V:
        if a: a()
        p = os.path.join(HERE, "tests", "prof", "pink_%d_%s.png" % (f, k)); s.render.filepath = p; bpy.ops.render.render(write_still=True); print("PINK %d %-18s %s" % (f, k, lum(p)), flush=True)
        if b: b()

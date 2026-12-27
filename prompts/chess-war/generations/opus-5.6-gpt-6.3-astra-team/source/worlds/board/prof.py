"""what costs the time: one build, the same frame with parts switched off.  BK_WORLD, BK_FRAMES=1500,1645"""
import os, sys, time, ctypes
k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
HERE = r"{{FOLDER}}\worlds\board"; sys.path[:0] = [HERE, r"{{FOLDER}}\shared"]
import ramgate; ramgate.enter()
import bpy, bk_scene, look
W = os.environ.get("BK_WORLD", "king"); T = bk_scene.build(W); s = bpy.context.scene; look.gpu(s); s.render.resolution_percentage = 60; s.cycles.samples = 64; s.render.filepath = r"{{FOLDER}}\worlds\board\tests\prof.png"; s.render.use_persistent_data = True
def grp(*p): return [o for o in bpy.data.objects if o.name.startswith(p)]
sets = [("all", []), ("no eclipse", grp("KG_eclipse")), ("no banks", grp("BD_bank")), ("no sea+towers", grp("BD_cloudsea", "BD_tower")), ("no embers", grp("KG_rise", "KG_embers", "KG_chips")), ("no smoke", grp("KG_col")), ("no slabs", grp("BD_burn", "BD_slab")), ("no pieces", [o for o in bpy.data.objects if o.name.startswith("KG_b") and o.name[4] in "KQRBNP" or o.name.startswith("KG_w")]), ("no scar", grp("KG_scar", "KG_trench"))]
for f in [int(x) for x in os.environ.get("BK_FRAMES", "1645").split(",")]:
    s.frame_set(f); bpy.ops.render.render()                                             # warm up
    for n, obs in sets:
        st = [o.visible_camera for o in obs]; hid = []
        for o in obs:
            ad = o.animation_data
            if ad and ad.action: hid.append((o, ad.action)); ad.action = None
            o.hide_render = True
        t = time.time(); bpy.ops.render.render(); dt = time.time()-t
        for o in obs: o.hide_render = False
        for o, a in hid: o.animation_data.action = a
        print("PROF f%d %-14s %.1fs" % (f, n, dt), flush=True)
    w = s.world.node_tree; bg = [q for q in w.nodes if q.type == "BACKGROUND"][0]; l = bg.inputs[0].links[0]; src = l.from_socket; w.links.remove(l); t = time.time(); bpy.ops.render.render(); print("PROF f%d plain sky      %.1fs" % (f, time.time()-t), flush=True); w.links.new(src, bg.inputs[0])

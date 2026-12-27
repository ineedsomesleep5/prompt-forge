"""which soft thing costs time. args: -- world frame [frame]   each variant at 50 % size, 96 samples (full size = about 4 x), first picture of a frame is thrown away"""
import os, sys, time, ctypes
k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
HERE = r"{{FOLDER}}\worlds\board"; sys.path[:0] = [HERE, r"{{FOLDER}}\shared"]
import bpy, ramgate; ramgate.enter(); a = [x for x in sys.argv[sys.argv.index("--")+1:] if x != "--"]; W = a[0]
import bk_scene, look, gate; T = bk_scene.build(W); s = T["s"]; look.gpu(s); gate.refresh(W); c = s.cycles; cards = [o for o in s.objects if any(m.type == "NODES" for m in o.modifiers) and bpy.data.objects.get(o.name+"_card")]; vols = [o for o in s.objects if o.type == "VOLUME"]; print("CARDS", len(cards), "VOLUMES", len(vols), len({o.data.name for o in vols}))
def shot(nm, steps=256, rate=1., cd=True, vo=True, tr=64, pct=50):
    hid = [o for o in ([] if cd else cards)+([] if vo else vols) if not o.hide_render]; anim = {}
    for o in hid: anim[o] = o.animation_data.action if o.animation_data else None; 
    for o in hid:
        if anim[o]: o.animation_data.action = None
        o.hide_render = True
    s["cw_volume"] = "0,%d,%g,1" % (steps, rate); look.apply(s, W, 96, True); c.transparent_max_bounces = tr; s.render.resolution_percentage = pct; s.render.filepath = os.path.join(HERE, "tests", "prof", "%d_%s.png" % (s.frame_current, nm)); t = time.time(); bpy.ops.render.render(write_still=True); print("PROF f%d %-22s %.1fs" % (s.frame_current, nm, time.time()-t), flush=True)
    for o in hid:
        o.hide_render = False
        if anim[o]: o.animation_data.action = anim[o]
for f in a[1:]:
    s.frame_set(int(f)); shot("warm", 64, 4.); shot("full"); shot("steps96_r3", 96, 3.); shot("steps64_r5", 64, 5.); shot("steps32_r8", 32, 8.); shot("nocards_96r3", 96, 3., cd=False); shot("novolumes", vo=False); shot("nothing", cd=False, vo=False)
print("PROF DONE")

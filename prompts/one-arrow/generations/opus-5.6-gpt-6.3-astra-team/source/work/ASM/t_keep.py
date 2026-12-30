"""T_R01.blend --python work/ASM/t_keep.py -- R01 70 name=regex name=regex ...   only objects matching the regex keep their own motion blur; every variant is a complete new sync, 50 %, 24 spp"""
import sys; src = open("work/ASM/t_blur.py", encoding="utf8").read(); exec(src[:src.index("B = [o for o in O if o.type in")]); import numpy as np
r.use_persistent_data = False; V = [x.split("=", 1) for x in a[2:]]; ORIG = {o.name: o.cycles.use_motion_blur for o in bpy.data.objects}; SH = json.loads(s.get("shutter", "{}")); r.motion_blur_shutter = SH.get(str(f), .5); os.makedirs("work/ASM/cost", exist_ok=True)
def one(tag):
    s.frame_set(f); r.filepath = ROOT + f"/work/ASM/cost/k{f}_{tag}.exr"; t = time.time(); print("== START", tag, flush=True); bpy.ops.render.render(write_still=True); print("== END", tag, round(time.time() - t, 1), flush=True)
for tag, rx in V:
    n = 0
    for o in bpy.data.objects:
        if o.type == "CAMERA": continue
        k = ORIG[o.name] if rx == "ORIG" else bool(rx != "NONE" and re.search(rx, o.name)); n += k
        try: o.cycles.use_motion_blur = k
        except Exception: pass
    print("KEEP", tag, n, flush=True); one(tag)
qlock.unlease(held)

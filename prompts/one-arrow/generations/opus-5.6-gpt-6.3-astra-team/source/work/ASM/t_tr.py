"""same frame, same seed, different limits: time and picture difference.  T_R01.blend --python work/ASM/t_tr.py -- R01 60,10 32,16,12,8 [spp] [key]"""
import bpy, sys, os, json, time
ROOT = os.getcwd(); sys.path[:0] = [ROOT + "/render", ROOT + "/tools", ROOT + "/core"]; import finalset, farm, qlock
a = sys.argv[sys.argv.index("--") + 1:]; sec = a[0]; F = [int(x) for x in a[1].split(",")]; V = [json.loads(x) for x in a[2].split(",")]; spp = int(a[3]) if len(a) > 3 else 96; key = a[4] if len(a) > 4 else "transparent_max_bounces"
s = bpy.context.scene; r = s.render; SH = json.loads(s["shutter"]); base = {**farm.table(sec, {}), "samples": spp}; held = []; os.makedirs("work/ASM/tr", exist_ok=True)
def go(n, v, save=True):
    finalset.apply(s, {**base, key: v}); s.frame_set(n); r.motion_blur_shutter = SH.get(str(n), .5); r.filepath = f"{ROOT}/work/ASM/tr/{sec}_{n:04d}_{v}.exr" if save else f"{ROOT}/work/ASM/tr/_warm.exr"; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
for n in F:
    base["samples"] = 2; go(n, V[-1], False); base["samples"] = spp
    for v in V: print(f"TR {sec} f{n} {key}={v}: {go(n, v):.1f} s", flush=True)


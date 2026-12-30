"""opens a locked section, renders one warm frame with several settings; Cycles' own log tells where the time goes:  R01 60 "96;128;128,adaptive_threshold=.015" """
import bpy, sys, os, json, time
ROOT = os.getcwd(); sys.path[:0] = [ROOT + "/render", ROOT + "/tools", ROOT + "/core"]; import finalset, farm, qlock
a = sys.argv[sys.argv.index("--") + 1:]; sec, f, V = a[0], int(a[1]), a[2].split(";"); s = bpy.context.scene; r = s.render; SH = json.loads(s["shutter"]); base = farm.table(sec, {}); held = qlock.lease(60); print("GPU alone", len(held), flush=True)
def go(n, opt):
    finalset.apply(s, {**base, **opt}); s.frame_set(n); r.motion_blur_shutter = SH.get(str(n), .5); r.filepath = f"{ROOT}/work/ASM/cost/spp_{sec}_{n:04d}_{len(OUT)}.exr"; t = time.time(); print("== START", n, opt, flush=True); bpy.ops.render.render(write_still=True); OUT.append((n, opt, round(time.time() - t, 1))); print("== TIME", OUT[-1], flush=True)
OUT = []; go(f - 1, {"samples": 4})
for i, v in enumerate(V):
    p = v.split(","); o = {"samples": int(p[0])}; o.update({k: json.loads(x) for k, x in (q.split("=") for q in p[1:])}); go(f + (i % 2), o)
qlock.unlease(held); print("RESULT", OUT, flush=True)

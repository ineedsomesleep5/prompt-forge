"""q.py gpu -- --python work/ASM/t_cost.py -- R04 370 [spp,spp]  : what a FINAL frame of this section costs (farm settings, 1080p, warm frames), RAM/VRAM. Pictures: work/ASM/cost/"""
import sys, time, os, threading, subprocess; sys.path.insert(0, 'core'); sys.path.insert(0, 'render'); import film, lod, finalset, json; from common import *
A = args(); sec = A[0]; f = int(A[1]); SP = [int(x) for x in (A[2] if len(A) > 2 else "96,128").split(",")]; lo, hi = json.load(open(P("core/sections.json")))[sec]; t0 = time.time(); S = film.build([f], (lo, hi)); s = S.scene
film.settings(S, 96, 1, final=True); film.still_blur(S); s.frame_set(f); lod.join_instances(list(s.objects), measure=True); lod.fit(S, list(s.objects), 1.0); finalset.apply(s, finalset.table(sec)); tb = time.time() - t0; top = [0, 0]; run = [1]
def watch():
    while run[0]:
        top[0] = max(top[0], film.commit_now())
        try: top[1] = max(top[1], int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split()[0]) / 1024)
        except Exception: pass
        time.sleep(.5)
threading.Thread(target=watch, daemon=True).start(); os.makedirs(P("work/ASM/cost"), exist_ok=True); out = []; g = f
def go(spp, tag=""):
    global g
    s.cycles.samples = spp; t = time.time(); s.frame_set(g); s.render.motion_blur_shutter = S.cam_at(g).shutter; a = time.time() - t; s.render.filepath = P("work/ASM/cost", f"{sec}_{spp}_{g:04d}.exr"); bpy.ops.render.render(write_still=True); g += 1; return a, time.time() - t
c = go(16); sys.path.insert(0, P("tools")); import qlock; tl = time.time(); held = qlock.lease(100); print(f"GPU alone after {time.time()-tl:.0f}s, others now: {qlock.running('gpu')}", flush=True); c1 = go(16); print(f"COSTx {sec} f{f}: build {tb:.0f}s, first {c[1]:.1f}s, warm at 16 spp {c1[1]:.1f}s (frame_set {c1[0]:.1f}s)", flush=True)
for n in SP: r = [go(n)[1]]; out.append((n, sum(r) / len(r))); print(f"COSTx {sec} {n} spp {r}", flush=True)
qlock.unlease(held); run[0] = 0; print(f"COST {sec} f{f}: build {tb:.0f}s | frame_set {c1[0]:.1f}s | 16 spp {c1[1]:.1f}s | " + " | ".join(f"{n} spp {t:.1f}s" for n, t in out) + f" | commit peak {top[0]:.1f} GB | GPU in use (all jobs) {top[1]:.1f} GB", flush=True)

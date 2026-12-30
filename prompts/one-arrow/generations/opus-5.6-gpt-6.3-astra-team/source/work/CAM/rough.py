"""rough cut renderer: builds film.py's scene, freezes everything except --live modules (the world runs 40-160x slow anyway), renders a range fast.
q.py gpu --prio -- --python work/CAM/rough.py -- --range 169-312 --step 1 --scale .5 --spp 8 --live ARROW --only ... --out stills/CAM/r1"""
import sys, os, time; sys.path.insert(0, 'core')
import film, bpy, argparse
from film import *
a = argparse.ArgumentParser(); a.add_argument("--range"); a.add_argument("--missing", action="store_true"); a.add_argument("--step", type=int, default=1); a.add_argument("--scale", type=float, default=.5); a.add_argument("--spp", type=int, default=8); a.add_argument("--live", default="ARROW"); a.add_argument("--only", default=""); a.add_argument("--without", default=""); a.add_argument("--out", default="stills/CAM/r"); a.add_argument("--set", default=""); a.add_argument("--frames"); a.add_argument("--noblur", action="store_true"); a.add_argument("--mid", type=int); a.add_argument("--exr", action="store_true")
a = a.parse_args(args()); names = lambda t: [x.strip().upper() for x in t.split(",") if x.strip()]; opt = {}
for kv in filter(None, a.set.split(",")):
    k, _, v = kv.partition("="); opt[k] = json.loads(v) if v[:1].isdigit() else v
lo, hi = rng(a.range); frames = [int(x) for x in a.frames.split(",")] if a.frames else list(range(lo, hi + 1, a.step)); ext0 = "exr" if a.exr else "png"
if a.missing and not a.frames: frames = [f for f in frames if not os.path.exists(os.path.join(P(a.out), f"F_{f:04d}.{ext0}"))]
frames.sort(key=lambda f: (f % 2 == 0, f))          # odd frames first: whatever happens, a complete 12 fps version exists early
if not frames: print("ROUGH nothing to do"); sys.exit(0)
S = build(frames, (lo, hi), opt, names(a.only), names(a.without)); s = S.scene

try: import lod; t0 = time.time(); lod.join_instances(list(s.objects)); print(f"LOD {time.time()-t0:.0f}s", flush=True)
except Exception as e: print("LOD failed", repr(e)[:200], flush=True)
settings(S, a.spp, a.scale, not a.noblur, True); s.render.use_persistent_data = True; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 1; s.cycles.glossy_bounces = 2; s.cycles.adaptive_threshold = .1; s.cycles.transparent_max_bounces = 12
live = set(names(a.live)); keep = set()
def flat(v):
    if v is None or isinstance(v, (bool, int, float, str)): return []
    try: return S.objs(v)
    except Exception: return []
def nts(nt):
    if nt is None or nt in keep: return
    keep.add(nt)
    for n in nt.nodes:
        if getattr(n, "node_tree", None): nts(n.node_tree)
for m, obs in [(k, flat(v)) for k, v in S.made.items()]:
    if m.upper() in live:
        for o in obs:
            try: keep.add(o)
            except ReferenceError: continue
            if o.data: keep.add(o.data); keep.add(getattr(o.data, "shape_keys", None))
            for md in o.modifiers: nts(getattr(md, "node_group", None))
            for sl in o.material_slots:
                if sl.material: keep.add(sl.material); nts(sl.material.node_tree)
if s.camera: keep.add(s.camera); keep.add(s.camera.data)
s.frame_set(a.mid or (lo + hi) // 2); n = 0
for lib in (bpy.data.objects, bpy.data.meshes, bpy.data.lights, bpy.data.node_groups, bpy.data.curves, bpy.data.armatures, bpy.data.shape_keys):
    for d in lib:
        if d not in keep and d.animation_data: d.animation_data_clear(); n += 1
for m in bpy.data.materials:
    if m not in keep and m.node_tree and m.node_tree.animation_data: m.node_tree.animation_data_clear(); n += 1
for o in bpy.data.objects:
    if o not in keep:
        o.cycles.use_motion_blur = False
print("FROZEN", n, "live", len(keep), flush=True); out = P(a.out); os.makedirs(out, exist_ok=True); film.gpu_slot(); fmt(s, "exr" if a.exr else "png"); ext = "exr" if a.exr else "png"; t0 = time.time()
for f in frames:
    t = time.time(); s.frame_set(f); s.render.motion_blur_shutter = S.cam_at(f).shutter; s.render.filepath = os.path.join(out, f"F_{f:04d}.{ext}")
    for k in range(6):          # the graphics card is shared: wait and try again when somebody else fills it
        try: bpy.ops.render.render(write_still=True); break
        except RuntimeError as e: print("RETRY", f, str(e)[:80].replace("\n", " "), flush=True); time.sleep(6 + 4 * k)
    else: sys.exit(3)
    print(f"RF {f} {time.time()-t:.2f}", flush=True)
print(f"ROUGH {len(frames)} frames {time.time()-t0:.0f}s")

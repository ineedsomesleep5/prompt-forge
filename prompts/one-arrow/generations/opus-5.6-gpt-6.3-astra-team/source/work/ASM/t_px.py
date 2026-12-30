"""T_Rxx.blend --python work/ASM/t_px.py -- R01 f1,f2,..   own movement of every object during the shutter, in PIXELS at 1920 (camera fixed). No GPU."""
import bpy, sys, json, re, collections, numpy as np, time
a = sys.argv[sys.argv.index("--") + 1:]; sec = a[0]; F = [int(x) for x in a[1].split(",")]; s = bpy.context.scene; SH = json.loads(s.get("shutter", "{}")); T0 = time.time()
def snap(fr):
    s.frame_set(int(fr), subframe=fr - int(fr)); d = bpy.context.evaluated_depsgraph_get(); R = {}; I = collections.Counter()
    for i in d.object_instances:
        o = i.object; n = o.original.name; mb = o.original.cycles.use_motion_blur
        if not i.show_self: continue
        k = n + ("#" if i.is_instance else ""); I[k] += 1
        if I[k] > 40: continue
        M = np.array(i.matrix_world); v = None; g = o.data; N = 0
        at = g.attributes.get("position") if g is not None and hasattr(g, "attributes") else None
        if at and I[k] == 1:
            N = len(at.data); v = np.empty(N * 3, "f4"); at.data.foreach_get("vector", v); v = v.reshape(-1, 3)[:: max(1, N // 1500)]; v = v @ M[:3, :3].T + M[:3, 3]
        R[(k, I[k])] = (M[:3, 3].copy(), v, N, mb)
    return R, I
import bpy_extras
for f in F:
    sh = SH.get(str(f), .5); A, IA = snap(f - sh / 2); B, IB = snap(f + sh / 2); s.frame_set(f); cam = s.camera; C = np.array(cam.matrix_world); fpx = cam.data.lens / cam.data.sensor_width * 1920; W = np.linalg.inv(C); out = collections.defaultdict(lambda: [0., 0., 0])
    def px(p, q):
        P = p @ W[:3, :3].T + W[:3, 3]; Q = q @ W[:3, :3].T + W[:3, 3]; z = np.maximum(.05, -P[:, 2]); ok = (-P[:, 2] > .05) & (np.abs(P[:, 0]) < z * 1920 / fpx * .55) & (np.abs(P[:, 1]) < z * 1080 / fpx * .55)
        d = np.linalg.norm(Q[:, :2] - P[:, :2], axis=1) / z * fpx; return (float(d[ok].max()), float(np.percentile(d[ok], 90))) if ok.any() else (0., 0.)
    for k in A:
        if k not in B: continue
        va, vb = A[k][1], B[k][1]; m, p90 = px(va, vb) if va is not None and vb is not None and len(va) == len(vb) else px(A[k][0][None], B[k][0][None]); e = out[k[0]]
        if m > e[0]: e[0], e[1] = m, p90
        e[2] = max(e[2], A[k][2])
    L = sorted([q for q in out.items() if len(a) < 3 or not re.search(a[2], q[0])], key=lambda x: -x[1][0]); print(f"PX {sec} f{f} shutter {sh}  objects {len(L)}  over 1 px: {sum(v[0] > 1 for k, v in L)}  over .3: {sum(v[0] > .3 for k, v in L)}   {time.time() - T0:.0f}s", flush=True)
    for k, v in L[:26]:
        if v[0] > .15: print(f"PX   {k:42s} max {v[0]:7.2f}  p90 {v[1]:7.2f}  x{IA[k]} pts {v[2]}  blur {bpy.data.objects[k.rstrip('#')].cycles.use_motion_blur if k.rstrip('#') in bpy.data.objects else '?'}", flush=True)

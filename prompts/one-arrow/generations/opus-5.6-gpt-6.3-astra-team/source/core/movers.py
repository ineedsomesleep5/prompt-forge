"""movers.py (ASM)  Which objects need their OWN motion blur? Measured, not guessed: how far each one moves during the shutter, in pixels at 1920, with the camera held still.
Only what really moves keeps it; everything else (armour, hair, ground, standing army) gets the camera's blur only. One moving thing with many polygons makes every ray 2-4x slower."""
import bpy, json, collections, time, re
import os, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P90, MAX = 2.5, 6.          # a box blur of 2 px on armour cannot be seen; small bright things that streak: from 1.2 px
SMALL = re.compile(r"EMBER|SPARK|SNOW|DUST|FROST|DROP|FLY|WF_|ASH|ARROW", re.I)
def _snap(s, fr):
    s.frame_set(int(fr), subframe=fr - int(fr)); d = bpy.context.evaluated_depsgraph_get(); R = {}; I = collections.Counter()
    for i in d.object_instances:
        if not i.show_self: continue
        o = i.object; k = o.original.name; I[k] += 1
        if I[k] > 60: continue
        M = np.array(i.matrix_world); v = None; g = o.data; at = g.attributes.get("position") if I[k] <= 2 and g is not None and hasattr(g, "attributes") else None
        if at is not None and len(at.data):
            v = np.empty(len(at.data) * 3, "f4"); at.data.foreach_get("vector", v); n = len(at.data); v = v.reshape(-1, 3)[:: max(1, n // 1500)]; v = v @ M[:3, :3].T + M[:3, 3]
        R[(k, I[k])] = v if v is not None else M[:3, 3][None].copy()
    return R
def measure(s, frames, shutter=None):
    """{object name: [max px, 90 % px, frame of the maximum]}"""
    SH = shutter or json.loads(s.get("shutter", "{}")); out = {}
    for f in frames:
        sh = SH.get(str(f), SH.get(f, .5)); A, B = _snap(s, f - sh / 2), _snap(s, f + sh / 2); s.frame_set(f); cam = s.camera; W = np.linalg.inv(np.array(cam.matrix_world)); fpx = cam.data.lens / cam.data.sensor_width * 1920
        for k in A:
            if k not in B: continue
            p, q = A[k], B[k]
            if len(p) != len(q): m = p9 = 99.           # changing number of points: cannot be compared, keep it as it is
            else:
                P = p @ W[:3, :3].T + W[:3, 3]; Q = q @ W[:3, :3].T + W[:3, 3]; z = np.maximum(.05, -P[:, 2]); ok = (-P[:, 2] > .05) & (np.abs(P[:, 0]) < z * 1920 / fpx * .55) & (np.abs(P[:, 1]) < z * 1080 / fpx * .55)
                if not ok.any(): continue
                e = (np.linalg.norm(Q[:, :2] - P[:, :2], axis=1) / z * fpx)[ok]; m, p9 = float(e.max()), float(np.percentile(e, 90))
            o = out.setdefault(k[0], [0., 0., f])
            if m > o[0]: o[0], o[2] = m, f
            o[1] = max(o[1], p9)
    return out
def pick(res):
    """names that keep their own blur"""
    out = []
    for k, (m, p9, f) in res.items():
        o = bpy.data.objects.get(k)
        if o is None: continue
        if p9 == 99. or m == 0. and any(x.type == 'MESH_CACHE' for x in o.modifiers): ok = o.cycles.use_motion_blur                 # number of points changes: stays as its owner set it
        else: ok = p9 > (1.2 if SMALL.search(k) else P90) or m > MAX
        if ok or o.get("blur"): out.append(k)
    return sorted(out)
GEO = ("MESH", "CURVES", "CURVE", "POINTCLOUD", "FONT", "SURFACE", "META", "VOLUME")
def apply(names):
    names = set(names); a = b = 0
    for o in bpy.data.objects:
        if o.type not in GEO: continue              # camera, lights and empties stay as they are (the camera's own blur is the whole point)
        k = o.name in names
        try:
            if o.cycles.use_motion_blur != k: o.cycles.use_motion_blur = k; a += 1
            b += k
        except Exception: pass
    print(f"MOVERS {b} objects with own motion blur ({a} switched)", flush=True)
def store(s, name, f0, f1, shutter):
    """at save time: measure, keep the names in the scene, write the table for previews and for people"""
    t = time.time(); F = frames_of(f0, f1, max(5, (f1 - f0) // 18)); res = measure(s, F, shutter); K = pick(res); s["movers"] = json.dumps(K); os.makedirs(os.path.join(ROOT, "render", "movers"), exist_ok=True)
    json.dump({"range": [f0, f1], "keep": K, "seen": {k: [round(v[0], 2), round(v[1], 2), v[2]] for k, v in res.items()}}, open(os.path.join(ROOT, "render", "movers", name + ".json"), "w"), indent=0)
    print(f"MOVERS {name}: {len(F)} frames measured, {len(K)} of {len(res)} objects move ({time.time() - t:.0f}s)", flush=True); return K
def frames_of(a, b, step=5): return sorted(set(range(a, b + 1, step)) | {b} | ({98, 99, 101, 103} if a <= 98 <= b else set()))

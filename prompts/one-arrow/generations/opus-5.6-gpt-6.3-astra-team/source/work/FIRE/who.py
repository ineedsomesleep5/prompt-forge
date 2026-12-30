import sys, math, json, os, random, struct, numpy as np; sys.path[:0] = ["core"]; import path, firetable
P = lambda *q: os.path.join(*q); F = {int(e["n"]): e for e in json.load(open("core/cams/FILM.json"))["f"]}
def rot(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
src = open("core/fire.py", encoding="utf8").read(); a = src.index("def _rot(") if "def _rot(" in src else src.index("def embers("); b = src.index('    me = bpy.data.meshes.new("FIRE_EMBERS")'); G = dict(np=np, math=math, json=json, os=os, random=random, path=path, P=P); G.update({k: getattr(firetable, k) for k in dir(firetable) if k.isupper()}); exec(src[a:b] + "    return p, sz, heat, vel\n", G); p, sz, heat, vel = G["embers"](None)
def pc(folder, base, f):
    D = np.load(f"cache/FIRE/{folder}/{base}.npz"); fh = open(f"cache/FIRE/{folder}/{base}.pc2", "rb"); h = fh.read(32); nv = struct.unpack("<i", h[16:20])[0]; ns = struct.unpack("<i", h[28:32])[0]; i = int(np.clip(f - int(D["F0"]), 0, ns - 1)); fh.seek(32 + i * nv * 12); return np.frombuffer(fh.read(nv * 12), np.float32).reshape(-1, 3), D
for f in map(int, sys.argv[1].split(",")):
    e = F[f]; M = rot(e["quat"]); k = e["lens"] / 36
    c = (p + vel * (path.tw(f) - 1.16) - np.array(e["loc"])) @ M; d = np.maximum(-c[:, 2], 1e-3); u = .5 + c[:, 0] / d * k; v = .5 - c[:, 1] / d * k * 16 / 9; px = sz / d * k * 1920; i = np.nonzero((c[:, 2] < -.02) & (u > 0) & (u < 1) & (v > 0) & (v < 1) & (px > 7))[0]
    print(f"f{f} EMBERS", [(int(q), round(float(u[q]), 2), round(float(v[q]), 2), f"{px[q]:.0f}px", f"{d[q]:.2f}m", round(float(heat[q]), 2)) for q in i])
    A, D = pc("banner2", "burst", f); fc = D["faces"]; c = (A - np.array(e["loc"])) @ M; q = c[fc].mean(1); ex = np.linalg.norm(A[fc].max(1) - A[fc].min(1), axis=1); d = np.maximum(-q[:, 2], 1e-3); u = .5 + q[:, 0] / d * k; v = .5 - q[:, 1] / d * k * 16 / 9; px = ex / d * k * 1920; i = np.nonzero((q[:, 2] < -.02) & (u > -.05) & (u < 1.05) & (v > 0) & (v < 1) & (px > 7))[0]; i = i[np.argsort(-px[i])][:6]
    print(f"f{f} BURST", [(round(float(u[j]), 2), round(float(v[j]), 2), f"face {px[j]:.0f}px", f"{d[j]:.2f}m") for j in i])

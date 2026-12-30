"""embers of core/fire.py (old) against a new version: which change, and can any of them be seen where the film is already approved"""
import sys, math, json, os, random, numpy as np; sys.path[:0] = ["core"]; import path, firetable
P = lambda *q: os.path.join(*q); F = {int(e["n"]): e for e in json.load(open("core/cams/FILM.json"))["f"]}
def get(fn):
    src = open(fn, encoding="utf8").read(); a = src.index("def _rot(") if "def _rot(" in src else src.index("def embers("); b = src.index('    me = bpy.data.meshes.new("FIRE_EMBERS")'); G = dict(np=np, math=math, json=json, os=os, random=random, path=path, P=P); G.update({k: getattr(firetable, k) for k in dir(firetable) if k.isupper()}); exec(src[a:b] + "    return p, sz, heat, vel, rnd.uniform()\n", G); return G["embers"](None)
o, n = get(sys.argv[1]), get(sys.argv[2]); print("count", len(o[0]), len(n[0]), "| places, heat, speed same", all(np.array_equal(o[i], n[i]) for i in (0, 2, 3)), "| random stream same", o[4] == n[4]); ch = np.nonzero(o[1] != n[1])[0]; print("changed sizes", len(ch))
def rot(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def seen(f, i, sz): e = F[f]; c = (o[0][i] + o[3][i] * (path.tw(f) - 1.16) - np.array(e["loc"])) @ rot(e["quat"]); d = np.maximum(-c[:, 2], 1e-3); k = e["lens"] / 36; ok = (c[:, 2] < -.02) & (np.abs(c[:, 0]) < d * .52 / k) & (np.abs(c[:, 1]) < d * .30 / k); return ok, sz[i] / d * k * 1920, d
for a, b in ((1, 120), (115, 480), (486, 764), (764, 808), (809, 846)):
    wo = wn = 0; vis = set(); al = np.arange(len(o[0]) - 2600)
    for f in range(a, b + 1):
        ok, px, d = seen(f, ch, o[1]); vis |= set(ch[ok & (px > .25)].tolist()); ok, px, d = seen(f, al, n[1]); wn = max(wn, px[ok].max(initial=0)); ok, px, d = seen(f, al, o[1]); wo = max(wo, px[ok].max(initial=0))
    print(f"f{a}-{b}: changed ones visible {len(vis)}; largest ember old {wo:.0f} px, new {wn:.0f} px", flush=True)

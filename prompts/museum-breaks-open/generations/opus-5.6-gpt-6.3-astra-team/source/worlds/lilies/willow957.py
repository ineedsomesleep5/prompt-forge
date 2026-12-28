"""the garden willows from the camera of 957, without Blender: python -B willow957.py out.png"""
import re, sys, math, numpy as np, ll_geo as G, camlite as C; from math import pi; from PIL import Image, ImageDraw
src = open("ll_scene.py", encoding="utf-8").read(); body = src[src.index("def tube("):src.index("def sway(")]
class O:
    def __init__(s, *a): pass
class bpy:
    class data:
        class objects: new = staticmethod(lambda *a: O(*a))
class _L: link = staticmethod(lambda o: None)
class C_X: objects = _L
cap = {}; L_WIL = M_BARK = sway = None
def mesh(n, parts, m, *a): cap["wood"] = parts
def obj(*a, **k): pass
def scatter(n, s_, P, rot, s, kind, *a, **k): cap["P"], cap["rot"], cap["s"], cap["k"] = P, rot, s, kind
exec(body); W, H = 960, 1200; im = np.zeros((H, W, 3))+.82; Z = np.full((H, W), 1e9); f = 957
rows = eval(re.search(r"for i, \(x, y, H, W, n\) in enumerate\((\(\(.*?\)\))\): weeping", src).group(1)); print(rows)
ST = [np.concatenate([p["V"] for p in G.willow_strand(80+i, 3.3+.25*i, 135, 2, up=0.)])[::9] for i in range(6)]; COL = [(.25, .55, .15), (.55, .75, .2), (.2, .4, .5), (.7, .6, .2), (.6, .3, .5), (.45, .85, .35)]
def splat(X, col):
    uv, ok, d = C.project(np.c_[-X[:, 0], X[:, 1], -X[:, 2]], f); x, y = (uv[:, 0]*W).astype(int), (uv[:, 1]*H).astype(int); m = ok&(x >= 0)&(x < W)&(y >= 0)&(y < H); x, y, d = x[m], y[m], d[m]; o = np.argsort(-d); x, y, d = x[o], y[o], d[o]; q = d < Z[y, x]; im[y[q], x[q]] = np.array(col)*(.7+.3*np.random.random((int(q.sum()), 1))); Z[y[q], x[q]] = d[q]
for i, (x, y, h, w, n) in enumerate(rows):
    weeping("w", 200+i, h, w, n, None, None, (0, 0, 0), low=2.5 if i == 5 else 1.1); X = []
    for p, r, s, k in zip(cap["P"], cap["rot"], cap["s"], cap["k"]): V = ST[int(k)]*s; c, q = math.cos(r[2]), math.sin(r[2]); X.append(np.stack([V[:, 0]*c-V[:, 1]*q+p[0]+x, V[:, 0]*q+V[:, 1]*c+p[1]+y, V[:, 2]+p[2]+.3], 1))
    splat(np.concatenate(X), COL[i]); splat(np.concatenate([q["V"] for q in cap["wood"]])+np.array([x, y, .3]), (.1, .06, .03))
for p in G.bridge(3): splat(p["V"], (.2, .4, .9))
Image.fromarray((np.clip(im, 0, 1)*255).astype("uint8")).save(sys.argv[1])

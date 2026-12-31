"""Cheap true motion blur for 36,000 pieces (seat O1).

OptiX uploads one motion transform per moving instance, about 70 microseconds each: 2.5 s per frame if everything moves.
1. Inside one shutter the WHOLE world is shifted by -(fall since the middle of the frame): house, lights, air and camera hang on one empty, the
   pieces get the same shift in their data. A shift of everything does not change the picture, but now the falling chandelier stands still.
2. A piece whose own way across the picture within the shutter is below PX pixels (or which is out of view) keeps its middle position exactly,
   so Cycles sees no motion there. The camera's own movement still blurs it correctly.
"""
import numpy as np
import freefall_common as fc
import camera as cam
CAP = dict(rows=20000, shards=16000)
PX = 1.0                                   # blur length in pixels of a 1920 wide picture below which a piece is held
_c = {"f": None}; _x = [1.0]; root = None; stats = {}


def shift(x):
    """what is added to everything at fractional frame x"""
    f = round(x); return 0.0 if x == f or f >= 447 else -float(fc.fall_z(x) - fc.fall_z(f))


def _pack(r): return tuple(np.array(a) for a in r[:3]) + tuple(r[3:])


def wrap(fn, name, half):
    def g(t, *a):
        x = _x[0]; f = round(x); k = (name, f)
        if k not in _c:
            for old in [q for q in _c if isinstance(q, tuple) and q[0] == name]: _c.pop(old)
            T = lambda y: _pack(fn(float(fc.phys(y)), *a)); h = cam.shutter(f) / 2; mid, lo, hi = T(f), T(f - h), T(f + h)
            lo[0][:, 2] += shift(f - h); hi[0][:, 2] += shift(f + h)
            P, M, L, _, _ = cam.at(f); d = (mid[0] - P) @ M; z = -d[:, 2]; r = half(len(z)) * mid[2]; near = np.maximum(np.maximum(z, np.linalg.norm(d, axis=1) * .3) - r, .02)
            turn = 2 * np.arccos(np.clip(np.abs((lo[1] * hi[1]).sum(1)), 0, 1)); way = np.linalg.norm(hi[0] - lo[0], axis=1) + turn * r
            px = way / near * L / 36 * 1920; w = near * 18 / L * 1.15 + r + .05
            seen = (z > -r) & (np.abs(d[:, 0]) < w) & (np.abs(d[:, 1]) < w * .62 + .05); move = (px > PX) & seen & (mid[2] > 0); cap = CAP.get(name, 20000)
            if move.sum() > cap: move &= px >= np.partition(px[move], -cap)[-cap]          # in the thick of the burst only the fastest ones
            for o in (lo, hi):
                for i in range(2): o[i][~move] = mid[i][~move]
                o[2][:] = mid[2]
            _c[k] = (h, lo, mid, hi); stats[name] = (int(move.sum()), len(move))
        h, lo, mid, hi = _c[k]; e = x - f
        return mid if abs(e) < 1e-4 else hi if abs(e - h) < 1e-3 else lo if abs(e + h) < 1e-3 else _pack(fn(t, *a))
    return g


def install(scene, o2mod, colls, rows):
    """after all builds: colls = collections that hang on the empty, rows = the instancers of O2 (they carry the shift in their data)"""
    import bpy
    global root
    root = bpy.data.objects.new("o1_world", None); scene.collection.objects.link(root)
    for c in colls:
        for o in c.all_objects:
            if o.parent is None and o not in rows and o is not root: o.parent = root
    m = o2mod.motion; T = m.T; half = np.array([np.linalg.norm(k["half"]) for k in T["kinds"]])[T["kind"]]
    m.state = wrap(m.state, "rows", lambda n: half if len(half) == n else np.full(n, .02)); m.shards = wrap(m.shards, "shards", lambda n: np.full(n, .012)) if m.shard_info() is not None else m.shards

    def pre(sc, *a):
        _x[0] = float(sc.frame_current_final); root.location = (0, 0, shift(_x[0]))
    pre.o1 = True; bpy.app.handlers.frame_change_pre.insert(0, pre); pre(scene)

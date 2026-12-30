"""exploded faces: longest edges per material in every built man / actor (all key poses).   longedge.py -- files..."""
import sys, glob; sys.path[:0] = ['core']; from common import *; import numpy as np
for f in sorted(glob.glob(P("work/ARMY/data/act_*.blend")) + ("acts" not in args()) * glob.glob(P("work/ARMY/data/sol_*.blend"))):
    with bpy.data.libraries.load(f) as (a, b): b.objects = [o for o in a.objects if o.startswith("ACT") or o.endswith("_0")]
    for o in b.objects:
        me = o.data; n = len(me.vertices); E = np.empty(len(me.edges) * 2, 'i'); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); sets = {}
        c = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', c); sets['co'] = c.reshape(-1, 3)
        for k in me.attributes:
            if k.name[0] == 'p' and k.name[1:].isdigit(): q = np.empty(n * 3, 'f'); k.data.foreach_get('vector', q); sets[k.name] = q.reshape(-1, 3)
        vm = np.zeros(n, 'i'); mi = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('material_index', mi); ls = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('loop_start', ls); lv = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', lv); cnt = np.diff(np.r_[ls, len(lv)]); vm[lv] = np.repeat(mi, cnt)
        for nm, X in sets.items():
            L = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); bad = L > .11; ex = np.abs(X).max(0).round(2)
            if bad.sum() > 0 and (L.max() > .16) or ex.max() > 2.6 or not np.isfinite(X).all(): print("LONG", o.name, nm, "edges", int(bad.sum()), "max %.2f" % L.max(), "extent", ex, {me.materials[i].name if me.materials[i] else i: int((vm[E[bad, 0]] == i).sum()) for i in np.unique(vm[E[bad, 0]])}, flush=True)
        bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True)
print("checked")

"""is FIRE in the saved scene the same as core/fire.py now?  t_same.py -- BLEND FRAME"""
import sys; sys.path[:0] = ["core"]; import bpy, film, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; f = int(a[1]); S = film.build([f], None, {}, ["FIRE"], []); mine = {o.name: o for o in bpy.data.objects if o.name.startswith("FIRE") and o.type == 'MESH'}; key = lambda o: o.name
with bpy.data.libraries.load(__import__("os").path.abspath(a[0]), link=False) as (A, B): B.objects = [n for n in A.objects if n.startswith("FIRE")]
def data(me): v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); r = [v]; [r.append(np.array([x for d in me.attributes[n].data for x in (d.vector if hasattr(d, 'vector') else (d.value,))], np.float32)) for n in ("vel", "size", "ember") if n in me.attributes]; return np.concatenate(r)
th = {o.name.split(".0")[0]: o for o in B.objects if o and o.type == 'MESH'}; print("T_SAME objects saved", len(th), "now", len(mine), "only saved", sorted(set(th) - set(mine))[:12], "only now", sorted(set(mine) - set(th))[:12])
for n in sorted(set(th) & set(mine)):
    p, q = data(mine[n].data), data(th[n].data); ok = p.shape == q.shape and np.abs(p - q).max(initial=0) < 1e-4
    if n == "FIRE_EMBERS" or not ok: print("T_SAME", n, "same" if ok else "DIFFERENT", p.shape, q.shape, flush=True)

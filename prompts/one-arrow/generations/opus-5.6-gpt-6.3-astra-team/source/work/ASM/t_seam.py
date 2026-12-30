"""--python work/ASM/t_seam.py -- R07 R08 625    builds both sections and lists what differs in that frame: lights, objects (visible), materials' numbers"""
import sys, os, json; sys.path[:0] = [os.getcwd() + "/core"]; import bpy
a = sys.argv[sys.argv.index("--") + 1:]; sys.argv = sys.argv[:sys.argv.index("--") + 1]; import film; SEC = json.load(open("core/sections.json")); f = int(a[2])
def snap(sec):
    S = film.build([f], tuple(SEC[sec])); s = S.scene; film.still_blur(S); s.frame_set(f); d = bpy.context.evaluated_depsgraph_get(); L = {}; O = {}; I = {}
    for o in s.objects:
        e = o.evaluated_get(d); m = e.matrix_world; p = tuple(round(v, 2) for v in m.translation)
        if o.type == "LIGHT": L[o.name] = dict(on=not e.hide_render, e=round(e.data.energy, 3), col=tuple(round(c, 2) for c in e.data.color), at=p, typ=e.data.type, size=round(getattr(e.data, "size", getattr(e.data, "shadow_soft_size", 0)), 3), link=(o.light_linking.receiver_collection.name if o.light_linking.receiver_collection else None), nm=e.data.node_tree.name if e.data.node_tree else None)
        elif not e.hide_render: O[o.name] = (o.type, not e.hide_render, p, tuple(round(v, 2) for v in m.to_scale()))
    M = {}
    for m in bpy.data.materials:
        if not m.node_tree: continue
        q = m.evaluated_get(d) if m.users else m
        for n in q.node_tree.nodes:
            for i in n.inputs:
                if not i.is_linked and hasattr(i, "default_value") and isinstance(i.default_value, (int, float)): M[(m.name, n.name, i.identifier)] = round(i.default_value, 4)
            if n.type == "VALUE": M[(m.name, n.name, "out")] = round(n.outputs[0].default_value, 4)
    return L, O, M
A = snap(a[0]); B = snap(a[1]); nm = ("LIGHT", "OBJ", "MAT")
for k in range(3):
    x, y = A[k], B[k]; only = [n for n in x if n not in y], [n for n in y if n not in x]; print(f"DIFF {nm[k]} only {a[0]}: {[(n, x[n]) for n in only[0] if 'ARMY_live' not in n][:60] if k < 2 else len(only[0])}"); print(f"DIFF {nm[k]} only {a[1]}: {[(n, y[n]) for n in only[1] if 'ARMY_live' not in n][:60] if k < 2 else len(only[1])}")
    n_ = 0
    for n in x:
        if n in y and x[n] != y[n]: n_ += 1; n_ < 45 and print(f"DIFF {nm[k]} {n}: {x[n]} | {y[n]}")

import bpy, hashlib
def sig(m):
    a = []
    for n in m.node_tree.nodes: a.append((n.name, tuple(repr(i.default_value) if not hasattr(i, "default_value") or not hasattr(i.default_value, "__len__") else tuple(i.default_value) for i in n.inputs if hasattr(i, "default_value"))))
    a += sorted((l.from_node.name, l.from_socket.name, l.to_node.name, l.to_socket.name) for l in m.node_tree.links); return hashlib.md5(repr(a).encode()).hexdigest()[:8], len(m.node_tree.nodes)
b = {m.name: sig(m) for m in bpy.data.materials if m.node_tree}; gb = {g.name: len(g.nodes) for g in bpy.data.node_groups}
code = open(r"{{FOLDER}}/seats/DECAY/water_near.py").read()
exec(code); c = {m.name: sig(m) for m in bpy.data.materials if m.node_tree}; print("CHANGED", [k for k in c if c[k] != b.get(k)], {g.name: (gb.get(g.name), len(g.nodes)) for g in bpy.data.node_groups if gb.get(g.name) != len(g.nodes)})
exec(code); d = {m.name: sig(m) for m in bpy.data.materials if m.node_tree}; print("SECOND RUN CHANGED", [k for k in d if d[k] != c[k]])
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.nodes.get("DK_Wet"):
        W = m.node_tree.nodes["DK_Wet"]; print("MAT", m.name, m.users, W.node_tree.name, {i.name: (i.links[0].from_node.name if i.is_linked else (round(i.default_value, 4) if isinstance(i.default_value, float) else "")) for i in W.inputs if i.type == "VALUE"}, "swap keys", [(k.co[0], k.co[1], k.interpolation) for f in (m.node_tree.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if m.node_tree.animation_data else []) for k in f.keyframe_points][:4])
from mathutils import noise as mn, Vector
import random, math
random.seed(1); s = 2.3; h = 1e-3; q = []
for _ in range(4000):
    p = Vector((random.uniform(0, 90), random.uniform(0, 90), 0)); f = lambda v: .5 * (mn.noise(v * s) + .5 * mn.noise(v * s * 2)) / 1.5 * 1.0
    q.append(((f(p + Vector((h, 0, 0))) - f(p)) / h) ** 2 + ((f(p + Vector((0, h, 0))) - f(p)) / h) ** 2)
print("RMS slope per unit", math.sqrt(sum(q) / len(q)), "-> with ripple 34:", math.sqrt(sum(q) / len(q)) * 34 * 1e-4)

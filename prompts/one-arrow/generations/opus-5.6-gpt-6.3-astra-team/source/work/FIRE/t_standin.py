import sys, os; sys.path.insert(0, 'core'); sys.path.insert(0, 'beats')
from common import *
import fire, B5
reset(); s = setup_render(w=640, h=360, spp=16)
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.08, .11, .16, 1)
bpy.ops.mesh.primitive_plane_add(size=600)
class S: f0 = 1; f1 = 864
fire.build(S); B5.build(S)
for i, (l, t) in enumerate((((0, 0, 2), (50, 0, 3)), ((40, 1, 1.7), (52, 0, 1.7)), ((3, 0, 1.6), (-10, 0, 1.7)))):
    camera(l, t, 28, name=f"C{i}"); s.frame_set(400); render(f"stills/FIRE/standin_{i}.png")

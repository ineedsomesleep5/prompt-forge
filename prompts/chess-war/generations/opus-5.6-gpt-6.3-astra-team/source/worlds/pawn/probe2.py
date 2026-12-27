import bpy, sys
sys.path[:0] = [r"{{FOLDER}}\shared"]
import ramgate; ramgate.enter()
bpy.ops.wm.open_mainfile(filepath=r"{{FOLDER}}\worlds\pawn\pawn_dev.blend")
for m in bpy.data.materials:
    if "marble" in m.name and m.node_tree:
        r = [tuple(round(q.inputs[i].default_value, 3) for i in (1, 2, 3, 4)) for q in m.node_tree.nodes if q.type == "MAP_RANGE"]
        print("PROBE", m.name, "users", m.users, "veined", m.get("pn_veined"), "wide", (.175, 0, 0, 1) in r, "old", (.135, 0, 0, 1) in r)

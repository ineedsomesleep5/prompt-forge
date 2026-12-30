import bpy, sys; sys.path[:0] = [r"{{FOLDER}}/common"]
import decay as dk
p, fr = sys.argv[sys.argv.index("--") + 1], [int(v) for v in sys.argv[sys.argv.index("--") + 2:]]; bpy.ops.wm.open_mainfile(filepath=p, load_ui=False); s = bpy.context.scene; n = p[-11:]
D = [o for o in bpy.data.objects if o.name.startswith("DECAY")]; F = [o for o in D if "F_only" in o.name]; m = next((q for q in bpy.data.materials if q.node_tree and q.node_tree.nodes.get("DK_Swap")), None)
print(n, "DECAY objects", len(D), "F_only", [o.name[13:] for o in F], "swap material", m.name if m else None)
if m: ims = [(k, m.node_tree.nodes[k].image.name, tuple(m.node_tree.nodes[k].image.size), bool(m.node_tree.nodes[k].image.packed_file)) for k in ("DK_Map", "DK_MapB") if m.node_tree.nodes.get(k)]; print(n, ims)
for f in fr: s.frame_set(f); print(n, f, "swap", m.node_tree.nodes["DK_Swap"].outputs[0].default_value if m else None, "hidden", [o.hide_render for o in F])
print(n, "missing here:", sorted(set("COURT CONC UPPER ESC FOOD WEST".split()) - {o.name.split("_")[-1].split(".")[0] for o in D if "litter" in o.name}), sorted(o.name[6:] for o in D)[:60])

"""Puts every seat's current file together the quick way and saves seats/DECAY/test/stage.blend. args after --: names to skip"""
import sys, os
sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, ct, decay as dk, traceback
s = ct.reset(); skip = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; R = ct.ROOT + "/seats/"
def get(seat, f, c):
    p = f"{R}{seat}/out/{f}"
    if c in skip or not os.path.exists(p): return None
    try: return ct.append(p, c)
    except Exception as e: print("SKIP", c, e)
shell = get("SHELL", "shell.blend", "SHELL") or get("SHELL", "grey.blend", "GREY")
for seat, f, c in (("LIGHT", "light.blend", "LIGHT"), ("SHOPS", "shops.blend", "SHOPS"), ("MACHINES", "clock.blend", "CLOCK"), ("MACHINES", "esc.blend", "ESC"), ("MACHINES", "ride.blend", "RIDE"), ("MACHINES", "small.blend", "SMALL"), ("MACHINES", "screens.blend", "SCREENS"),
                   ("TABLE", "table.blend", "TABLE"), ("TABLE", "food.blend", "FOOD"), ("DECAY", next((a[5:] for a in skip if a.startswith("part_")), "decay.blend") if False else next((a for a in skip if a.endswith(".blend")), "decay.blend"), "DECAY")): get(seat, f, c)
for o in bpy.data.objects:                                            # the greybox floor gets my floor
    if o.type == "MESH" and "floor_ground" in o.name:
        for m in dk.mats(o):
            if m.node_tree.nodes.get("DK_Wet") is None and not any(n.type == "GROUP" and n.node_tree and n.node_tree.name.startswith("DECAY_floor") for n in m.node_tree.nodes):
                p = dk.principled(m)[0]; t = m.node_tree; g = t.nodes.new("ShaderNodeGroup"); g.node_tree = dk.floor_group(); i = p.inputs["Base Color"]
                if i.is_linked: t.links.new(i.links[0].from_socket, g.inputs["Color"])
                else: g.inputs["Color"].default_value = i.default_value
                t.links.new(g.outputs[0], dk._out(m).inputs[0])
for o in [o for o in bpy.data.objects if 'puddle' in o.name.lower() or o.name in ('GREY_plants',)]: bpy.data.objects.remove(o)
ct.film_camera(s)
if s.world is None and bpy.data.worlds: s.world = bpy.data.worlds[0]
try:
    import power; power.apply(s)
except Exception: traceback.print_exc()
s.cycles.use_light_tree = True; s.cycles.max_bounces = min(s.cycles.max_bounces, 6)
bpy.ops.wm.save_as_mainfile(filepath=R + "DECAY/test/stage.blend"); print("STAGE", [c.name for c in s.collection.children], "objects", len(bpy.data.objects))

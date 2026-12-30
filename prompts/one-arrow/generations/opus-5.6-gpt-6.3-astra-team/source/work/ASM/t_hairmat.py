import bpy
bpy.ops.wm.open_mainfile(filepath="render/locked/T_R01.blend")
for n in ("HAIR_B_DRAW_mane", "HAIR_B_DRAW_face"):
    o = bpy.data.objects[n]
    for s in o.material_slots:
        m = s.material; print("MAT", n, m.name, m.library and m.library.name, [(x.type, x.node_tree.name if x.type == "GROUP" and x.node_tree else "") for x in m.node_tree.nodes])
        for l in m.node_tree.links:
            if l.to_node.type in ("OUTPUT_MATERIAL", "MIX_SHADER", "ADD_SHADER", "GROUP"): print("   ", l.from_node.type, l.from_socket.name, "->", l.to_node.type, l.to_socket.name)
    a = o.data.attributes["radius"].data; print("radius", min(x.value for x in a[:20000]), max(x.value for x in a[:20000]))
c = bpy.context.scene; print("SHAPE", c.cycles_curves.shape, c.cycles_curves.subdivisions, c.render.hair_type)

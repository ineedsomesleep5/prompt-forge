import bpy
s = bpy.context.scene
for m in bpy.data.materials:
    t = m.node_tree
    if t and t.nodes.get("DK_Near"):
        print("NEAR in", m.name, "users", m.users)
        if t.animation_data and t.animation_data.action:
            for f in t.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: print("KEYS", f.data_path, [(k.co[0], round(k.co[1], 3), k.interpolation) for k in f.keyframe_points])
        n = t.nodes["DK_Near"]
        for i in n.inputs: print("IN", i.name, i.links[0].from_node.name if i.is_linked else i.default_value)
        for l in n.outputs[0].links: print("OUT ->", l.to_node.name, l.to_node.type)
        W = t.nodes["DK_Wet"]
        for k in ("Ripple", "Film", "Blur"): print(k, W.inputs[k].links[0].from_node.name if W.inputs[k].is_linked else W.inputs[k].default_value)
for n in ("DECAY_F_only_CONC", "DECAY_F_only_ESC", "DECAY_strips_old", "DECAY_palms_COURT", "DECAY_palms_ESC", "DECAY_tree_leaves", "DECAY_litter_UPPER"):
    o = bpy.data.objects.get(n); print("OBJ", n, len(o.data.vertices) if o else None)

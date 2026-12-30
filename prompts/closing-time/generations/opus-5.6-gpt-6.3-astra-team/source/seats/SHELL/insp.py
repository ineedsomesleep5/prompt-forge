import bpy,sys
s=bpy.context.scene; s.frame_set(793)
n=0
for o in s.objects:
    if "ct_ev" in o and o.name.startswith("SHELL_") and "BAR" in o.name and n<14: n+=1; print("INS",o.name,o["ct_ev"],"lit",round(float(o.get("lit",-1)),2),"cath",o.get("cath"),"fate",o.get("ct_fate"),"hide",o.hide_render,[m.name if m else None for m in o.data.materials])
o=s.objects.get("SHELL_floor_ground"); print("INS floor",o.data.name,[m.name for m in o.data.materials],[ (nd.name,nd.node_tree.name) for m in o.data.materials for nd in m.node_tree.nodes if nd.type=="GROUP"])
for m in o.data.materials:
    for nd in m.node_tree.nodes:
        if nd.type=="TEX_IMAGE" and nd.image: print("INS img",nd.image.name,tuple(nd.image.size),"packed",bool(nd.image.packed_file),nd.image.filepath)

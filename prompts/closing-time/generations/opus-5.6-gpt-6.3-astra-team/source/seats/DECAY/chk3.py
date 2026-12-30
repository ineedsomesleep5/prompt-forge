import bpy
t=bpy.data.materials["SHELL_terrazzo"].node_tree
for n in t.nodes:
    if n.type=="GROUP": print("CHK",n.name,n.label,n.node_tree.name,[(s.name,s.links[0].from_node.name) for s in n.inputs if s.links],"->",[l.to_node.name for o in n.outputs for l in o.links])
o=[n for n in t.nodes if n.type=="OUTPUT_MATERIAL"]; print("CHK",[(n.name,n.is_active_output,n.inputs[0].links[0].from_node.name) for n in o])

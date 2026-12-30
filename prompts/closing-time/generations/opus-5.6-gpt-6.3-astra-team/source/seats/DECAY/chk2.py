import bpy
def show(tag):
    m=bpy.data.materials.get("SHELL_terrazzo"); t=m.node_tree
    for n in t.nodes:
        if n.type=="OUTPUT_MATERIAL": print("CHK",tag,n.name,n.is_active_output,n.target,[(l.from_node.name,l.from_node.type,l.from_socket.name) for l in n.inputs[0].links])
    def back(n,d=0):
        if d>4: return
        for s in n.inputs:
            for l in s.links:
                if s.type=="SHADER" : print("CHK","  "*d,n.name,"<-",l.from_node.name,l.from_node.type); back(l.from_node,d+1)
    for n in t.nodes:
        if n.type=="OUTPUT_MATERIAL": back(n)
show("stage")
with bpy.data.libraries.load(r"{{FOLDER}}/seats/SHELL/out/shell.blend") as (s,d): d.materials=["SHELL_terrazzo"]; print("CHK src",[x for x in s.materials if "terr" in x])
bpy.data.materials["SHELL_terrazzo"].name="old"; [setattr(m,"name","SHELL_terrazzo") for m in bpy.data.materials if m.name.startswith("SHELL_terrazzo.")]
show("shell.blend")

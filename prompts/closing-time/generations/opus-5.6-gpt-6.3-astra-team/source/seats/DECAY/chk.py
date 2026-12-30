import sys; sys.path[:0]=[r"{{FOLDER}}/common",r"{{FOLDER}}/seats/DECAY"]
import bpy, numpy as np, ct
im=bpy.data.images.load(ct.COMMON+"/decay_maps/ground.exr"); im.colorspace_settings.name="Non-Color"; im.alpha_mode="CHANNEL_PACKED"; W,H=im.size; a=np.empty(W*H*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(H,W,4); b=np.load(ct.COMMON+"/decay_maps/ground.npy").astype(np.float32)
print("CHK",W,H,im.channels,[ (round(float(a[...,k].mean()),3),round(float(b[...,k].mean()),3)) for k in range(4)], "absdiff",np.abs(a-b).max((0,1)))
for m in bpy.data.materials:
    t=m.node_tree
    if t and t.nodes.get("DK_Wet"):
        n=t.nodes["DK_Wet"]; k=t.nodes.get("DK_Map"); print("CHK mat",m.name,n.node_tree.name,[(s.name,bool(s.links),s.links[0].from_node.name if s.links else round(s.default_value,3) if s.type=="VALUE" else "") for s in n.inputs], "img",k.image.filepath if k else None, "out ->",[l.to_node.name for l in n.outputs[0].links], "users", m.users)
import floor_patch; floor_patch.run()
for m in bpy.data.materials:
    t=m.node_tree
    if t and t.nodes.get("DK_Wet"):
        n=t.nodes["DK_Wet"]; print("CHK after",m.name,n.node_tree.name,[(s.name,bool(s.links)) for s in n.inputs],"out ->",[l.to_node.name for l in n.outputs[0].links])
for o in bpy.data.objects:
    if "floor" in o.name.lower(): print("CHK obj",o.name,[s.material.name if s.material else None for s in o.material_slots])

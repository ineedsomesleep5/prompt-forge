import sys; sys.path[:0]=[r"{{FOLDER}}/common"]
import bpy, ct
s=ct.reset(); ct.append(ct.ROOT+"/seats/SHOPS/out/shops.blend","SHOPS"); n=0
for m in bpy.data.materials:
    if not m.node_tree or not m.users: continue
    for b in m.node_tree.nodes:
        if b.type!="BSDF_PRINCIPLED": continue
        i=b.inputs["Base Color"]; n+=1
        if i.is_linked: continue
        c=i.default_value; y=.2126*c[0]+.7152*c[1]+.0722*c[2]; met=b.inputs["Metallic"].default_value
        if (y>.8 or y<.015 or max(c[:3])>.9) : print("MAT %-34s %.3f metallic %.1f emission %.1f"%(m.name,y,met,b.inputs["Emission Strength"].default_value))
print("PRINCIPLED",n)

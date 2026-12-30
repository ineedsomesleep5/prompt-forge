"""takes the six headless bodies out of shops_hl.blend into the small file out/headless.blend"""
import sys; sys.path[:0]=[r"{{FOLDER}}/common"]
import bpy, ct, os
P=ct.ROOT+"/seats/SHOPS/out/"; s=ct.reset(); N=[f"SHOPS_FASHION_mann_{k}" for k in "ABCEFG"]
with bpy.data.libraries.load(P+"shops_hl.blend",link=False) as (a,b): b.objects=[n for n in N if n in a.objects]
O=[o for o in b.objects if o]; K=[]
for o in O: o.parent=None; o.animation_data_clear(); k=o.name; o.data.name="HL_"+k; h=bpy.data.objects.new("HL_"+k,o.data); K.append(h)
for i in bpy.data.images:
    if i.users and not i.packed_file and i.source=="FILE": i.pack()
bpy.data.libraries.write(P+"headless.tmp.blend",set(K),fake_user=True); os.replace(P+"headless.tmp.blend",P+"headless.blend"); print("WROTE",[k.name for k in K],os.path.getsize(P+"headless.blend"))

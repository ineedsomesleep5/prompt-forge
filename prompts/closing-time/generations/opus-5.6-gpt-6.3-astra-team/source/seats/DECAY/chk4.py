import sys; sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, numpy as np, ct, json
F=ct.load("camera.json")["frames"]
P=np.array([f["pos"] for f in F]);
print("CHK path",[ (i+1,[round(x,1) for x in F[i]["pos"]],round(F[i]["yaw"]),round(F[i]["pitch"])) for i in range(860,1440,30)])
T=[]
for pre in ("TABLE_table_i","TABLE_chair_i","TABLE_tray_i","TABLE_set_i","TABLE_bin_i","TABLE_ball_i","TABLE_straw_i","TABLE_pier_i","TABLE_oldcup","TABLE_island","TABLE_counter","TABLE_name","TABLE_hero_top"):
    r=[]
    for o in bpy.data.objects:
        if o.name.startswith(pre):
            c=sum((o.matrix_world@__import__("mathutils").Vector(b) for b in o.bound_box),__import__("mathutils").Vector())/8; d=np.linalg.norm(P[860:1160]-np.array(c),axis=1).min(); r.append((round(float(d),1),round(c.x,2),round(c.y,2),round(c.z,2),round(o.dimensions.x,2),round(o.dimensions.y,2),round(o.dimensions.z,2),round(o.rotation_euler.z,1)))
    r.sort(); print("CHK",pre,len(r),r[:14 if "table" in pre else 7])

import bpy,sys
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; x,y,r=map(float,a[:3])
for o in bpy.data.objects:
    if o.type!="MESH": continue
    b=[o.matrix_world@Vector(c) for c in o.bound_box]; mn=[min(p[i] for p in b) for i in range(3)]; mx=[max(p[i] for p in b) for i in range(3)]
    if mn[0]-r<x<mx[0]+r and mn[1]-r<y<mx[1]+r and mx[0]-mn[0]<4: print("NEAR",o.name,[round(v,2) for v in mn],[round(v,2) for v in mx],[c.name for c in o.users_collection])

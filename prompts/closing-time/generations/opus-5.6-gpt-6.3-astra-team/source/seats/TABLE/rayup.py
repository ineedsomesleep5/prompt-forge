import bpy
from mathutils import Vector
dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
for n,x,y,w,a,b in (('raft1',43.85,-2.25,.695,-1.31,1.31),('raft2',55.0,-4.6,.695,-.91,.91),('raft3',53.4,5.6,.695,-.91,.91)):
    for sx in (a,b):
        for sy in (-w,w):
            o=[]; p=Vector((x+sx,y+sy,8.5))
            for k in range(3):
                h,l,nn,i,ob,_=sc.ray_cast(dg,p,Vector((0,0,1)))
                if not h: break
                o.append((ob.name,round(l.z,3))); p=l+Vector((0,0,.002))
            print('UP',n,round(sx,2),round(sy,2),o)

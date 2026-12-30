import bpy,numpy as np
R=[(44.25,-2.4,8.386),(56.9,-4.9,8.42),(56.6,4.7,8.40)]
for f in (970,1100):
    bpy.context.scene.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.type!='MESH': continue
        M=np.array(o.matrix_world); b=np.array([c[:] for c in o.bound_box])@M[:3,:3].T+M[:3,3]; lo,hi=b.min(0),b.max(0)
        if lo[0]<41 or hi[2]<7: continue
        near=[i+1 for i,r in enumerate(R) if (lo[0]-1.1<r[0]<hi[0]+1.1) and (lo[1]-1.0<r[1]<hi[1]+1.0)]
        print('FAN',f,o.name,np.round((lo+hi)/2,2),'size',np.round(hi-lo,2),'over/under raft',near)

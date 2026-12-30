import sys; sys.path.insert(0,'core'); from common import *; import numpy as np
s=reset(); 
for f,cn in (("publish/F_lite_MASK_A_n.blend","MASK_A"),("publish/F_lite_KABUTO_A_n.blend","KABUTO_A"),("publish/F_lite_SLEEVES_A_n.blend","SLEEVES_A"),("publish/F_lite_CUIRASS_A_n.blend","CUIRASS_A"),("publish/BODY.blend","BODY")):
    c=append_collection(f,cn); bpy.context.view_layer.update()
    for o in c.all_objects:
        if o.type!='MESH': continue
        v=np.array([o.matrix_world@x.co for x in o.data.vertices]); print(o.name, len(v), 'lo',v.min(0).round(3),'hi',v.max(0).round(3),'uv',[u.name for u in o.data.uv_layers],'mats',[m.material.name for m in o.material_slots if m.material][:4])
b=next(o for o in bpy.data.collections["BODY"].all_objects if o.type=='MESH' and len(o.data.vertices)>5000); v=np.array([b.matrix_world@x.co for x in b.data.vertices])
for z in np.arange(1.40,1.80,.02):
    k=abs(v[:,2]-z)<.01
    if k.sum() and True: q=v[k]; q=q[abs(q[:,0])<.12]; print('z %.2f x %.3f y %.3f..%.3f'%(z,abs(q[:,0]).max(),q[:,1].min(),q[:,1].max()))

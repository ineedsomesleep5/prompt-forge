import bpy, os, sys, json, time
ROOT=os.getcwd(); sys.path[:0]=[os.path.join(ROOT,"core"),os.path.join(ROOT,"render")]
s=bpy.context.scene; r=s.render; c=s.cycles
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
c.device='GPU'; c.samples=48; c.use_adaptive_sampling=False; r.use_persistent_data=True; r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,100
x=bpy.data.collections.get("CAM_NOT_FIRE"); print("SM set", [o.name for o in x.objects] if x else None)
br=[o for o in bpy.data.objects if "breath" in o.name.lower() and o.type!='EMPTY']; print("SM breath", [(o.name,o.type,o.hide_render) for o in br])
import numpy as np
for o in br:
    if o.type in('MESH','POINTCLOUD'):
        pts=o.data.vertices if o.type=='MESH' else o.data.points
        a=np.array([o.matrix_world@v.co for v in pts]) if len(pts) else np.zeros((0,3))
        if len(a): d=[np.linalg.norm(a-np.array(q),axis=1) for q in ((35.3,-3.9,2.5),(34.8,4.8,3.0))]; print("SM",o.name,len(a),a.min(0).round(1),a.max(0).round(1),"nearest to the fire lamps",[round(float(k.min()),1) for k in d],"nearer than 6 m",[int((k<6).sum()) for k in d])
for l in bpy.data.objects:
    if l.type=='LIGHT' and l.light_linking.receiver_collection: print("SM link",l.name,l.light_linking.receiver_collection.name,[(o.name) for o in l.light_linking.receiver_collection.objects][:8])
r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.46,.66,.33,.57
im=r.image_settings; im.media_type='IMAGE'; im.file_format='PNG'; os.makedirs("stills/CAM/smudge",exist_ok=True)
def go(tag,fs):
    for f in fs: s.frame_set(f); r.filepath=os.path.join(ROOT,"stills/CAM/smudge",f"{tag}_{f}.png"); t=time.time(); bpy.ops.render.render(write_still=True); print("SM",tag,f,round(time.time()-t,1),"s",flush=True)
go("a",(277,)); vis={o:o.hide_render for o in br}
keep=[l for l in bpy.data.objects if l.type=='LIGHT' and l.light_linking.receiver_collection==x]
for l in keep: l.light_linking.receiver_collection=None
go("b",(277,))
for l in keep: l.light_linking.receiver_collection=x
for o in br:
    o.animation_data_clear(); o.hide_render=True
go("c",(277,))

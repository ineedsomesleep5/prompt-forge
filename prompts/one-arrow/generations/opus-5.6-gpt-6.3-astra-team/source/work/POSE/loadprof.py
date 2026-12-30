import sys,time; sys.path.insert(0,'core'); from common import *; import json, fighters as FT
reset(); N=list(FT.men()); t=time.time(); C=[]
for n in N:
    with bpy.data.libraries.load(P(f"publish/F_{n}.blend"),link=True) as (a,b): b.collections=[f"F_{n}"]
    C.append(b.collections[0]); bpy.context.scene.collection.children.link(b.collections[0])
print('LINK all %.1fs'%(time.time()-t), {k:len(getattr(bpy.data,k)) for k in ('materials','node_groups','images','objects','meshes','actions')}); t=time.time()
for o in bpy.context.view_layer.objects: o.select_set(True)
print(bpy.ops.object.make_local(type='ALL')); print('LOCAL %.1fs'%(time.time()-t), 'linked objects left',sum(o.library is not None for o in bpy.data.objects),'colls',[c.library is not None for c in bpy.data.collections][:4],'names',[o.name for o in bpy.data.objects][:8]); print(len(bpy.data.collections))

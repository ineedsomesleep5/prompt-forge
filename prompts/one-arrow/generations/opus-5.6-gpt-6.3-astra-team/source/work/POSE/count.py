import sys,time; sys.path.insert(0,'core'); from common import *; import numpy as np
n=args()[0]; reset(); t=time.time(); c=append_collection(f"publish/F_{n}.blend",f"F_{n}"); print('LOAD %.1fs'%(time.time()-t))
for o in c.objects:
    if o.type!='MESH': continue
    me=o.data; t=time.time(); bpy.context.view_layer.update(); ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=len(ev.data.polygons)
    print('OBJ',o.name,'faces',len(me.polygons),'eval',q,'keys',len(me.shape_keys.key_blocks) if me.shape_keys else 0,'mods',[m.type for m in o.modifiers],'attrs',[(a.name,a.data_type) for a in me.attributes if not a.name.startswith('.')][:12])
    if o.name.endswith('_body'):
        mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi); k=np.bincount(mi,minlength=len(me.materials))
        for i in np.argsort(-k)[:16]: print('   MAT',me.materials[i].name,k[i])
        g=np.array([ (v.groups[0].group if len(v.groups) else -1) for v in me.vertices]); names=[x.name for x in o.vertex_groups]; k=np.bincount(g+1,minlength=len(names)+1)
        print('   BONES',[(names[i-1],int(k[i])) for i in np.argsort(-k)[:14]])
print('IMAGES',len(bpy.data.images),sum(i.size[0]*i.size[1] for i in bpy.data.images)/1e6,'Mpx',sorted([(i.size[0],i.name) for i in bpy.data.images],reverse=True)[:12])
for o in c.objects:
    K=getattr(o.data,'shape_keys',None) if o.type=='MESH' else None
    if K: print('KEYS',o.name,'relative',K.use_relative,[round(b.value,2) for b in K.key_blocks],'action',bool(K.animation_data and K.animation_data.action))

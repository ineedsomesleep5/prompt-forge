import sys; sys.path.insert(0,'core'); from common import *; import numpy as np
a=args(); reset(); c=append_collection(f"publish/{a[0]}.blend",f"{a[0]}_{a[1]}"); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
for o in c.all_objects:
    if o.type!='MESH' or not any(k in o.name for k in a[2].split(',')): continue
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n=len(me.vertices); e=np.empty(len(me.edges)*2,np.int64); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2); lab=np.arange(n)
    for _ in range(300):
        m=np.minimum(lab[e[:,0]],lab[e[:,1]]); l2=lab.copy(); np.minimum.at(l2,e[:,0],m); np.minimum.at(l2,e[:,1],m); l2=l2[l2]
        if (l2==lab).all(): break
        lab=l2
    k=np.bincount(lab,minlength=n); mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi); ls=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_start',ls); lv=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',lv); fl=lab[lv[ls]]
    print('OBJ',o.name,'verts',n,'faces',len(me.polygons),'mods',[m.type for m in o.modifiers])
    for q in range(len(me.materials)):
        f=mi==q
        if not f.any(): continue
        u=np.unique(fl[f]); s,cn=np.unique(k[u],return_counts=True); od=np.argsort(-cn)[:6]; print('   ',me.materials[q].name if me.materials[q] else o.material_slots[q].material.name,'faces',f.sum(),'components',len(u),'sizes(count)',[(int(s[i]),int(cn[i])) for i in od])

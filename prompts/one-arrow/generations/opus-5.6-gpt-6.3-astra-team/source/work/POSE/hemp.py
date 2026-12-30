import sys; sys.path.insert(0,'core'); sys.path.insert(0,'work/POSE'); from common import *; import compact as CP, numpy as np
c=append_collection('publish/F_kick1.blend','F_kick1')
for o in c.objects:
    if o.type!='MESH' or '_body' not in o.name: continue
    idx=np.empty(len(o.data.polygons),np.int32); o.data.polygons.foreach_get('material_index',idx); n=np.bincount(idx,minlength=len(o.material_slots))
    print('BODY',o.name,'uv',[u.name for u in o.data.uv_layers],'attr',[a.name for a in o.data.attributes if not a.name.startswith('.')])
    for i,s in enumerate(o.material_slots):
        if s.material and any(k in s.material.name.lower() for k in('hemp','sleeve','lame','plate','iron','kote')): print('  MAT',s.material.name,n[i],sorted(CP.reads(s.material)))
m=next(m for m in bpy.data.materials if 'hemp' in m.name.lower())
def dump(nt,d=0):
    for n in nt.nodes:
        print('  '*d,'N',n.bl_idname,n.name,(n.node_tree.name if n.type=='GROUP' and n.node_tree else ''),[(l.from_node.name,l.to_socket.name) for i in n.inputs for l in i.links])
dump(m.node_tree)

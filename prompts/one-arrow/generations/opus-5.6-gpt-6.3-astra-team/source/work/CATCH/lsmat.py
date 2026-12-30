import sys; sys.path.insert(0,'core'); from common import *
c=append_collection('publish/SAM_A_CATCH.blend','SAM_A_CATCH')
M={}
for o in c.all_objects:
    t=o.type; n=len(o.data.polygons) if t=='MESH' else 0; md=[m.type[:6] for m in o.modifiers]
    print('O',o.name,t,n,o.get('part'),'P:',o.parent.name if o.parent else None,md, o.instance_type if o.type=='EMPTY' else '', 'SK' if getattr(o.data,'shape_keys',None) else '')
    for s in getattr(o,'material_slots',[]):
        if s.material: M.setdefault(s.material.name,[]).append(o.name)
for m,v in M.items():
    nt=bpy.data.materials[m].node_tree; g=[x.node_tree.name for x in nt.nodes if x.type=='GROUP' and x.node_tree]; p=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED']
    print('M',m,len(v),g,[(round(q.inputs['Coat Weight'].default_value,2),q.inputs['Coat Weight'].is_linked) for q in p])

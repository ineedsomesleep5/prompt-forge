import sys; sys.path.insert(0,'core'); from common import *; import numpy as np
for n in args():
    reset()
    with bpy.data.libraries.load(P(f'publish/F_{n}.blend'),link=False) as (a,b): b.collections=[f'F_{n}']
    for o in b.collections[0].objects:
        if o.type!='MESH': continue
        me=o.data; use={}
        def walk(nt,m,seen):
            for q in nt.nodes:
                if q.type=='ATTRIBUTE': use.setdefault(q.attribute_name,set()).add(m)
                elif q.type=='UVMAP': use.setdefault(q.uv_map or '<activeuv>',set()).add(m)
                elif q.type=='VERTEX_COLOR': use.setdefault(q.layer_name,set()).add(m)
                elif q.type=='TEX_COORD' and any(l.from_socket.name in('UV','Generated') for l in nt.links if l.from_node==q): [use.setdefault('<'+l.from_socket.name+'>',set()).add(m) for l in nt.links if l.from_node==q and l.from_socket.name in('UV','Generated')]
                elif q.type=='NORMAL_MAP': use.setdefault('tangent '+(q.uv_map or 'active'),set()).add(m)
                elif q.type=='GROUP' and q.node_tree and q.node_tree.name not in seen: walk(q.node_tree,m,seen|{q.node_tree.name})
        idx=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',idx); cnt=np.bincount(idx,minlength=max(1,len(me.materials)))
        for i,m in enumerate(me.materials):
            if m and m.node_tree: walk(m.node_tree,i,set())
        B=0; L=[]
        for k,ms in sorted(use.items()):
            at=me.attributes.get(k); 
            if at is None and not k.startswith(('<','tangent')): L.append((k,'MISSING')); continue
            f=sum(int(cnt[i]) for i in ms); dt=at.data_type if at else 'x'; dom=at.domain if at else 'CORNER'; w={'FLOAT':4,'FLOAT_VECTOR':16,'FLOAT2':8,'FLOAT_COLOR':16,'BYTE_COLOR':16,'BOOLEAN':4,'INT':4}.get(dt,16); per=w*(3 if dom=='CORNER' else 1 if dom=='FACE' else .5); B+=per; L.append((k,dt,dom,'%d%% of faces'%(100*f/len(me.polygons)),len(ms),'%.0fB'%per))
        print('ATTR',o.name,len(me.polygons)//1000,'k',len(me.vertices)//1000,'kv',len(me.materials),'mats; all attributes',len(me.attributes),'| exported',len(L),'~%.0f B/tri'%B); 
        if len(me.polygons)>100000: [print('   ',*x) for x in L]

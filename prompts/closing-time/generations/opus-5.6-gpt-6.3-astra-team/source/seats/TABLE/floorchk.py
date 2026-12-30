import bpy
for o in bpy.context.scene.objects:
    if o.type!='MESH' or not o.name.startswith('SHELL'): continue
    M=o.matrix_world; b=[M@__import__('mathutils').Vector(c) for c in o.bound_box]; lo=[min(q[i] for q in b) for i in range(3)]; hi=[max(q[i] for q in b) for i in range(3)]
    if lo[0]<52<hi[0] and lo[1]<-2<hi[1] and abs(hi[2]-4.8)<.08:
        print('FL',o.name,[m.name for m in o.data.materials if m][:6])
        for m in o.data.materials:
            if not m or not m.node_tree: continue
            for n in m.node_tree.nodes:
                for i in n.inputs:
                    if 'ust' in i.name: print('FL   ',m.name,n.name,i.name,'linked' if i.is_linked else i.default_value)

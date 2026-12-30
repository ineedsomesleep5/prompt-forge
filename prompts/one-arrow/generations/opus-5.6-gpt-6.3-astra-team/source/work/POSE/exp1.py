import sys,time; sys.path.insert(0,'core'); from common import *
mode=args()[0]
if mode=='make':
    for v in ('full','nomat','noanim'):
        reset(); c=append_collection("publish/F_parry2.blend","F_parry2")
        if v=='nomat':
            for m in list(bpy.data.materials): bpy.data.materials.remove(m)
        if v=='noanim':
            for a in list(bpy.data.actions): bpy.data.actions.remove(a)
        bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=P('tmp',f'POSE_x_{v}.blend'),compress=True)
        print('MADE',v,'mats',len(bpy.data.materials),'nodes',sum(len(m.node_tree.nodes) for m in bpy.data.materials if m.node_tree),'groupnodes',sum(len(g.nodes) for g in bpy.data.node_groups),'fcurves?',len(bpy.data.actions))
else:
    for v in ('full','nomat','noanim'):
        reset(); T=[]
        for i in range(6): t=time.process_time(); append_collection(f"tmp/POSE_x_{v}.blend","F_parry2"); T.append(round(time.process_time()-t,2))
        print('APP',v,T)

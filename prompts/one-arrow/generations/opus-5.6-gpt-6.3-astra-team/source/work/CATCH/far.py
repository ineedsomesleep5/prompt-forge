"""publish/SAM_A_FAR.blend: A as he waits (pose of f690), one mesh ~160k faces, for f433-699"""
import sys, os; sys.path.insert(0,'core'); sys.path.insert(0,'.'); from common import *; import samurai as SM, catch as C, lod
c=append_collection('publish/SAM_A_CATCH.blend','SAM_A_CATCH'); rig=SM.rig_of(c)
for o in list(c.all_objects):
    if o.get('part')=='EYE' or o.name.startswith('CATCH_ice') or 'KATANA_A_BLADE' in o.name or any(k in o.name for k in ('_mail.','_links.','_stitch','_rivets','_seam.','RAYSKIN','MENUKI','_fray','sodecords')): bpy.data.objects.remove(o)
D0=C.ready()
SM._D0['A_CATCH']=D0; p,D=C.solve(690); rig.matrix_world=SM.place_matrix(C.CATCH); rig.rotation_mode='XYZ'; SM.apply(rig,D,690); C.apply_cloth(c,D,690); SM.follow_thigh(c,D,D0,690); SM.hang(c,rig,D,p,690); bpy.context.scene.frame_set(690); bpy.context.view_layer.update()
import time; T0=time.time()
for o in list(c.all_objects):
    for m in o.modifiers:
        if m.type=='SUBSURF': m.levels=m.render_levels=0
    n=len(o.data.polygons) if o.type=='MESH' else 0
    if o.name.startswith('MASK_A_shell'):
        me=lod._cluster(o.data,__import__('numpy').full(len(o.data.vertices),.0022),exact=True); print('mask',n,len(me.polygons) if me else None); o.data=me or o.data
    elif n>9000 and not o.data.shape_keys and not o.modifiers:
        me=lod._cluster(o.data,__import__('numpy').full(len(o.data.vertices),.0035),[v.name for v in o.vertex_groups],exact=True); o.data=me or o.data
print('pre',time.time()-T0,sum(len(o.data.polygons) for o in c.all_objects if o.type=='MESH'),flush=True)
hair=[o for o in c.all_objects if o.type=='CURVES']
o=lod.realize([x for x in c.all_objects if x not in hair and x.type=='MESH'],'CATCH_A_far'); lod.small_images(o.data.materials,1024); print('FAR faces',len(o.data.polygons),time.time()-T0)
k=coll('SAM_A_FAR')
for x in list(o.users_collection): x.objects.unlink(o)
k.objects.link(o); print('FAR',len(o.data.polygons),tuple(o.dimensions),tuple(o.location))
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x)
bpy.data.orphans_purge(do_recursive=True); publish('SAM_A_FAR')

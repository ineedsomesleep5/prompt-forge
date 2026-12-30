import bpy,sys,numpy as np
sc=bpy.context.scene; bad=0
for f in (1,2,100,400,881,1040,1200,1249,1250,1256,1300,1345,1357,1370,1400,1440):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); o=bpy.data.objects.get('TABLE_coffee')
    if o:
        e=o.evaluated_get(dg); m=e.to_mesh(); v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); z=v[2::3]; b0=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',b0); dz=(z-b0[2::3])*1000; print('CHK',f,'finite',bool(np.isfinite(v).all()),'ripple mm min %.4f max %.4f'%(np.nanmin(dz),np.nanmax(dz))); bad+=not np.isfinite(v).all(); e.to_mesh_clear()
    if f in (1,1300):
        n=0
        for q in sc.objects:
            if q.type!='MESH': continue
            bb=np.array([c[:] for c in q.evaluated_get(dg).bound_box]);
            if not np.isfinite(bb).all() or not np.isfinite(np.array(q.matrix_world)).all(): n+=1; print('CHK BAD',f,q.name)
        print('CHK frame',f,'objects with bad bounds:',n)
print('CHK bad frames',bad)

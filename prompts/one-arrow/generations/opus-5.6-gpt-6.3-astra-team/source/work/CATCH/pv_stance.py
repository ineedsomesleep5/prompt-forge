import sys; sys.path.insert(0,'core'); from common import *; import samurai as S, catch as C, cam
s=reset(); c=append_collection("publish/BODY.blend","BODY"); rig=S.fix_rig(c,"RIG")
for part in S.PARTS:
    if part!='CLOTH': S.proxy(part,"A",c)
for o in list(c.objects):
    if o!=rig and (o.parent is None or o.parent.type=='ARMATURE') and not o.name.startswith("BODY_"): S.attach(o,rig)
rig.matrix_world=S.place_matrix(C.CATCH); s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.show_shadows=True; sh.background_type='VIEWPORT'; sh.background_color=(.45,.47,.5); s.display.render_aa='8'
print('PLACE z',C.CATCH['place'])
bpy.ops.mesh.primitive_plane_add(size=9,location=(80,0,C.CATCH['place'][3]-.02)); bpy.context.object.data.materials.append(S.mat('gr',(.3,.3,.3)))
i=0
for f in [int(x) for x in args()[0].split(',')]:
    r=[]; p=C.body_pose(f)
    with C.mygrip(): D=S.solve(p,r)
    S.apply(rig,D); bpy.context.view_layer.update(); print('F',f,*r,sep=' | ')
    a=[(Vector((76.6,-.5,1.35)),Vector((80,.0,1.0)),42)]
    if f>745: e=cam.at(f); a=[(Vector(e['loc']),Vector(e['loc'])+Vector(e['dir']),e['lens'])]
    s.render.resolution_x=480 if f<746 else 640; s.render.resolution_y=560 if f<746 else 360
    for l,t,n in a: camera(l,t,n); render(f'work/CATCH/tmp/st{i}.png'); i+=1

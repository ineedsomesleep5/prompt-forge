import sys; sys.path.insert(0,'core'); from common import *; import cam, catch as C, samurai as SM
c=append_collection('publish/SAM_A_CATCH.blend','SAM_A_CATCH'); rig=SM.rig_of(c); rig.matrix_world=SM.place_matrix(C.CATCH); s=bpy.context.scene
for i,f in enumerate([int(x) for x in args()[0].split(',')]):
    p,D=C.solve(f); SM.apply(rig,D,f); C.apply_cloth(c,D,f); SM.follow_thigh(c,D,C.ready(),f); SM.hang(c,rig,D,p,f)
s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_cavity=True; sh.show_shadows=True; sh.background_type='VIEWPORT'; sh.background_color=(.45,.47,.5); s.display.render_aa='5'
for o in c.all_objects: o.color=(.55,.35,.2,1) if o.get('part')=='CLOTH' else (.6,.5,.2,1) if 'crest' in o.name else (.35,.36,.40,1)
bpy.ops.mesh.primitive_plane_add(size=9,location=(80,0,C.CATCH['place'][3]-.02)); s.render.resolution_x=640; s.render.resolution_y=720
for i,f in enumerate([int(x) for x in args()[0].split(',')]):
    s.frame_set(f)
    for j,(l,t,n) in enumerate([((76.6,-.5,1.35),(80,.0,1.0),46),((79.2,-3.4,1.4),(80,0,1.0),46)]): camera(Vector(l),Vector(t),n); render(f'work/CATCH/tmp/fu{i}{j}.png')

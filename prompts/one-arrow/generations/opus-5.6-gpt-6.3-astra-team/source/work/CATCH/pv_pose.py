import sys; sys.path.insert(0,'core'); sys.path.insert(0,'work/CATCH'); from common import *; import samurai as S, pose as C, time
s=reset(); c=append_collection("publish/BODY.blend","BODY"); rig=S.fix_rig(c,"RIG")
for part in ("KABUTO","MASK","KATANA"): S.proxy(part,"A",c)
for o in list(c.objects):
    if o!=rig and (o.parent is None or o.parent.type=='ARMATURE') and not o.name.startswith("BODY_"): S.attach(o,rig)
r=[]
with C.mygrip(): D=S.solve(C.CATCH,r)
print('POSE place',[round(x,3) for x in C.CATCH['place']],*r,sep='\n   ')
W=S.place_matrix(C.CATCH); w=lambda b,v:[round(x,3) for x in W@D[b]@Vector(v)]
print('eye',w('head',C.CORNEA),'shoulderR',w('upperarm.R',S.J['upperarm.R'][0]),'elbow',w('forearm.R',S.J['forearm.R'][0]),'wrist',w('hand.R',S.J['hand.R'][0]),'pelvis',w('pelvis',S.J['pelvis'][0]))
S.apply(rig,D); rig.matrix_world=W; X=W@D['hold.R']
arrow=S.tube('ARR',[(78.86,0,1.6),(79.78,0,1.6)],[.00425]*2,c,S.mat('ar',(.6,.5,.3)),None); S.tube('ARRh',[(79.77,0,1.6),(79.80,0,1.6),(79.86,0,1.6)],[.004,.013,.0005],c,S.mat('st',(.7,.7,.75)),None,8,.2,Vector((0,0,1)))
import numpy as np; g=np.load('work/CATCH/hand/glove.npz'); me=bpy.data.meshes.new('h'); me.from_pydata((g['C_v']).tolist(),[],g['C_f'].tolist()); me.shade_smooth(); o=bpy.data.objects.new('h',me); s.collection.objects.link(o); o.matrix_world=X; me.materials.append(S.mat('gl',(.35,.2,.12)))
s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.show_shadows=True; sh.background_type='VIEWPORT'; sh.background_color=(.45,.47,.5); s.display.render_aa='8'
bpy.ops.mesh.primitive_plane_add(size=5,location=(80,0,C.CATCH['place'][3]-.02)); bpy.context.object.data.materials.append(S.mat('gr',(.3,.3,.3)))
V=[((77.0,-1.2,1.6),(80,0,1.05),35),((79.9,-3.4,1.4),(79.95,0,.95),40),((79.2,-.55,1.75),(79.82,0,1.58),35),((79.75,-.75,1.62),(79.8,0,1.58),40),((82.3,2.0,1.8),(80,0,1.1),35),((78.6,-.1,1.68),(80,.0,1.55),35)]
s.render.resolution_x=560; s.render.resolution_y=480
for i,(l,t,f) in enumerate(V): camera(l,t,f); render(f'work/CATCH/tmp/p{i}.png')

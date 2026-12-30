import bpy
s=bpy.context.scene; print('SC compositor',getattr(s,'compositing_node_group',None),s.render.use_compositing); g=getattr(s,'compositing_node_group',None)
if g: [print('SC   ',n.bl_idname,n.name) for n in g.nodes]
print('SC world',s.world.name if s.world else None,[ (n.bl_idname,n.name) for n in (s.world.node_tree.nodes if s.world else [])][:12]); v=bpy.context.view_layer; print('SC passes mist',v.use_pass_mist,'exposure',s.view_settings.exposure,s.view_settings.view_transform,s.view_settings.look)
import collections; c=collections.Counter()
for o in s.objects:
    if o.type=='LIGHT' and not o.hide_render: c[o.data.type]+=1
print('SC lights',c)
for f in (1190,):
    s.frame_set(f)
    L=sorted([(round(o.data.energy,1),o.name,o.data.type,[round(x,2) for x in o.matrix_world.translation]) for o in s.objects if o.type=='LIGHT' and not o.hide_render],reverse=True)[:12]; [print('SC',l) for l in L]

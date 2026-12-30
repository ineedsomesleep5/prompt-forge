import bpy
for c in bpy.data.collections:
    if 'AIR' in c.name.upper(): print('AIR coll',c.name,'hide',c.hide_render,[ (o.name,o.type,o.hide_render,[m.name for m in (o.data.materials if o.type=='MESH' else []) if m][:2]) for o in list(c.all_objects)[:8]])
for o in bpy.context.scene.objects:
    if any(k in o.name.lower() for k in ('air','haze','mote','fog')): print('AIR ob',o.name,o.type,'hide',o.hide_render,[c.name for c in o.users_collection])

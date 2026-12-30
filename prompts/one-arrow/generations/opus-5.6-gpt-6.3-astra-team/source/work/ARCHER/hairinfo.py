import bpy
for f in ('HAIR','MASK','SLEEVES','HANDS'):
    with bpy.data.libraries.load(__import__('os').path.abspath(f'publish/{f}.blend')) as (a, b): print('LIB', f, list(a.collections), len(a.objects)); b.collections=[c for c in a.collections if c.endswith('_B') or '_B_' in c][:6]
    for c in b.collections:
        print('COLL', c.name)
        for o in list(c.all_objects)[:40]: print('  ', o.name, o.type, len(o.data.vertices) if o.type=='MESH' else (len(o.data.curves) if o.type=='CURVES' else ''), [m.type+':'+m.name for m in o.modifiers], {k:(o[k] if not hasattr(o[k],'to_list') else '..') for k in o.keys()} if f!='MASK' else '', [k.name for k in o.data.shape_keys.key_blocks][:8] if getattr(o.data,'shape_keys',None) else '')

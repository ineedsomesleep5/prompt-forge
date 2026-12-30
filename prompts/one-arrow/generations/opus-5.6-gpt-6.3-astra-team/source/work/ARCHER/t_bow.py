import sys; sys.path.insert(0, 'core'); from common import *
with bpy.data.libraries.load(P('publish/BOW.blend')) as (a, b): b.collections = ['BOW']
for o in b.collections[0].all_objects: print('BOW', o.name, o.type, 'parent', o.parent.name if o.parent else None, o.parent_type if o.parent else '', 'loc', tuple(round(x, 3) for x in o.location), [m.type for m in o.modifiers], 'anim', bool(o.animation_data and o.animation_data.action))

import sys, os; sys.path.insert(0, 'core')
import bpy, film, arrow as A, cam
S = film.build([562], None, {}, ['ARROW', 'B6'], []); s = S.scene
print('GL objs', [(o.name, o.type, len(o.data.vertices) if o.type == 'MESH' else '', [m.name if m else None for m in o.data.materials] if o.type == 'MESH' else '', o.parent and o.parent.name) for o in bpy.data.objects if 'GLINT' in o.name or 'LIGHT' in o.name])
print('GL mats', [(m.name, m.users) for m in bpy.data.materials if 'GLINT' in m.name], 'warn', getattr(S, 'warnings', None))
o = bpy.data.objects['ARROW_GLINT']
for f in (552, 555, 562, 573):
    s.frame_set(f); w = o.matrix_world; print('GL', f, 'loc', [round(x, 3) for x in w.translation], 'scale', round(w.to_scale().x, 4), 'hide', o.hide_render, 'uv', [round(x, 3) for x in cam.project(tuple(w.translation), f)], 'foe', [round(x, 3) for x in A.foe_tip(f)])

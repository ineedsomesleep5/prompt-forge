import sys; sys.path.insert(0, 'core'); from common import *
import film, numpy as np
f = 60; S = film.build([f], None, {}, ["B1","ARROW","LOOK"], []); s = S.scene; s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); c = s.camera; M = c.matrix_world; fr = c.data.view_frame(scene=s)
tr, br, bl, tl = [Vector(v) for v in fr]
for px, py in ((551,275),(552,278),(549,272),(615,263),(498,270),(330,330),(400,350),(380,345),(450,400)):
    u, v = px / 768, py / 432; p = tl + (tr - tl) * u + (bl - tl) * v; d = (M.to_3x3() @ p).normalized(); o = M.translation.copy(); names = []
    for _ in range(14):
        h, l, n, i, ob, m = s.ray_cast(dg, o, d)
        if not h: break
        me = ob.evaluated_get(dg).data; names.append((ob.name, ob.get('part'), round((l - M.translation).length, 3), me.materials[me.polygons[i].material_index].name if hasattr(me, 'polygons') and i < len(me.polygons) and me.materials else None)); o = l + d * .002
    print('PICK', (px, py), names)

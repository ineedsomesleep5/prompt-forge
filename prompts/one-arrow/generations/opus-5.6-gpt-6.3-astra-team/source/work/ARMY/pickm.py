"""which material is under a pixel: pickm.py -- frame u,v u,v ... (0..1 from the top left); live files with army_next.py"""
import sys; sys.path[:0] = ['core', 'work/ARMY']; import f as FF, film; from common import *
a = args(); fr = int(a[0]); S = film.build([fr], None, {}, ["ARMY"], []); s = S.scene; film.settings(S, 8, .35, False, False, False); s.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get(); cam = s.camera.evaluated_get(dg); M = cam.matrix_world; tr, br, bl, tl = [M @ v for v in cam.data.view_frame(scene=s)]; o = M.translation
for q in a[1:]:
    u, v = map(float, q.split(",")); p = tl + (tr - tl) * u + (bl - tl) * v; h = s.ray_cast(dg, o, (p - o).normalized())
    if not h[0]: print("PICK", q, None); continue
    e = h[4].evaluated_get(dg); me = e.data; P_ = me.polygons[h[3]]; c = me.attributes.get("pc"); print("PICK", q, h[4].name, me.name, me.materials[P_.material_index].name, "pc", [round(x, 3) for x in (c.data[P_.vertices[0]].vector if c and c.data_type == 'FLOAT_VECTOR' else c.data[P_.vertices[0]].color if c else [])], "smooth", P_.use_smooth, flush=True)

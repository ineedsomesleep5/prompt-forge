"""what is under a pixel: pick.py -- frame modules u v (0..1 from the top left)"""
import sys; sys.path[:0] = ['core', 'work/ARMY']; import f as FF, film; from common import *
a = args(); fr = int(a[0]); S = film.build([fr], None, {"army": "stage"}, a[1].split(","), []); s = S.scene; film.settings(S, 8, .35, False, False, False); s.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get(); cam = s.camera.evaluated_get(dg); M = cam.matrix_world; fv = [M @ v for v in cam.data.view_frame(scene=s)]; tr, br, bl, tl = fv; o = M.translation
for du in (-.012, 0, .012):
    for dv in (-.02, 0, .02):
        u, v = float(a[2]) + du, float(a[3]) + dv; p = tl + (tr - tl) * u + (bl - tl) * v; h = s.ray_cast(dg, o, (p - o).normalized()); print("PICK", round(u, 3), round(v, 3), h[4].name if h[0] else None, h[4].data.name if h[0] else None, [round(q, 2) for q in h[1]])

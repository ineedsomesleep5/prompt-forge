import sys; sys.path.insert(0, 'core')
import bpy, film, numpy as np
S = film.build([116], None, {}, ['ARROW'], []); s = S.scene; o = next(x for x in bpy.data.objects if x.name.startswith('ARROW_A_SHAFT')); K = o.data.shape_keys.key_blocks; print('FL keys', [k.name for k in K])
b = np.zeros(len(o.data.vertices) * 3, 'f4'); K['Basis'].data.foreach_get('co', b)
for f in (90, 103, 105, 116, 300, 800):
    s.frame_set(f); print('FL', f, {k: round(K[k].value, 5) for k in ('FLS', 'FLC', 'F1Z')})
for nm in ('FLS', 'FLC'): q = b.copy(); K[nm].data.foreach_get('co', q); d = np.linalg.norm((q - b).reshape(-1, 3), axis=1); print('FL', nm, 'moved verts', int((d > 1e-4).sum()), 'max', round(float(d.max()), 3))

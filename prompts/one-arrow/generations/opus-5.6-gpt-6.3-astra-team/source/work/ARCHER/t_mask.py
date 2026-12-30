import sys; sys.path.insert(0, 'core'); from common import *; import numpy as np
with bpy.data.libraries.load(P('publish/SAM_B_DRAW.blend')) as (a, b): b.collections = ['SAM_B_DRAW']
for n in ('MASK_B_shell', 'MASK_B_teeth'):
    o = next(o for o in b.collections[0].all_objects if o.name == n); m = o.data; N = len(m.vertices); print('MSK', n, N)
    co = np.empty(N * 3, 'f'); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3); print('MSK co', co.min(0), co.max(0))
    for k in ('cav', 'high', 'fine', 'inner', 'root', 'rnd'):
        a = m.attributes.get(k)
        if a is None: continue
        v = np.empty(len(a.data), 'f'); a.data.foreach_get('value', v); print('MSK', k, a.domain, np.percentile(v, (1, 10, 25, 50, 75, 90, 97, 99.5)).round(3))
    a = m.attributes.get('rco'); v = np.empty(len(a.data) * 3, 'f'); a.data.foreach_get('vector', v); v = v.reshape(-1, 3); print('MSK rco', v.min(0), v.max(0))

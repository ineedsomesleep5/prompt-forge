"""points on B (gloves, sleeves, guards, helmet, snow caps) at the release -> work/ARCHER/burst.npz.  tools/q.py cpu -- --python work/ARCHER/burstpts.py"""
import sys; sys.path.insert(0, 'core'); from common import *; import numpy as np
reset(); c = append_collection('publish/SAM_B_DRAW.blend', 'SAM_B_DRAW'); s = bpy.context.scene; s.frame_set(97); dg = bpy.context.evaluated_depsgraph_get(); r = np.random.default_rng(4); out = {}
G = dict(gloveR=(lambda n: 'HANDS' in n and '_R_' in n, 5200), gloveL=(lambda n: 'HANDS' in n and '_L_' in n, 4200), sleeveL=(lambda n: 'SLEEVES' in n and '.L' in n and '_sode' not in n and any(k in n for k in ('splints', 'upperplates', 'elbow', 'cloth')), 3200), sleeveR=(lambda n: 'SLEEVES' in n and '.R' in n and '_sode' not in n and any(k in n for k in ('splints', 'upperplates', 'elbow', 'cloth')), 5200),
    sode=(lambda n: '_sode.' in n and '_snow' not in n, 3600), helm=(lambda n: 'KABUTO' in n and '_snow' not in n and 'cord' not in n, 3000), snow=(lambda n: n.endswith('_snow') or '_snow' in n, 2600))
for k, (test, n) in G.items():
    P_, N_, A_ = [], [], []
    for o in c.all_objects:
        if o.type != 'MESH' or o.hide_render or not test(o.name) or ('SLEEVES' not in o.name and 'HANDS' not in o.name and 'KABUTO' not in o.name and k != 'snow'): continue
        e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); v = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', v); t = np.empty(len(m.loop_triangles) * 3, 'i'); m.loop_triangles.foreach_get('vertices', t); e.to_mesh_clear()
        if not len(t): continue
        M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; t = t.reshape(-1, 3); a, b, d = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; q = np.cross(b - a, d - a); L = np.linalg.norm(q, axis=1) + 1e-12; P_.append(np.stack([a, b, d], 1)); N_.append(q / L[:, None]); A_.append(L / 2)
    if not P_: print('NONE', k); continue
    P_, N_, A_ = np.concatenate(P_), np.concatenate(N_), np.concatenate(A_); w = A_ * np.clip(N_[:, 2] + .55, .08, 1.5) * np.clip(.6 - N_[:, 1], .15, 1.4)     # more on top, more on the side of the lens
    i = r.choice(len(A_), n, p=w / w.sum()); u = r.random((n, 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; p = P_[i, 0] + (P_[i, 1] - P_[i, 0]) * u[:, :1] + (P_[i, 2] - P_[i, 0]) * u[:, 1:]; out[k + '_p'] = p.astype('f'); out[k + '_n'] = N_[i].astype('f'); print('PTS', k, n, p.min(0).round(2), p.max(0).round(2))
np.savez(P('work/ARCHER/burst.npz'), **out)

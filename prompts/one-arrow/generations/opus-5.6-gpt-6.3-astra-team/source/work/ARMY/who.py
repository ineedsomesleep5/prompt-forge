"""which men stand where in the picture (pure numpy): who.py layout frame [umin umax]"""
import numpy as np, json, sys; sys.path.insert(0, 'core'); from ground import ground_z as GZ
L = np.load(sys.argv[1]); meta = json.load(open('work/ARMY/stage/army_meta.json'))['soldiers']; d = {e['n']: e for e in json.load(open('core/cams/FILM.json'))['f']}; f = int(sys.argv[2]); e = d[f]; w, x, y, z = e['quat']; R = np.array([[1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)], [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)], [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)]]); k = e['lens'] / 36
m = L['men']; P = np.c_[m[:, :2], GZ(m[:, 0], m[:, 1])]; F = (P - e['loc']) @ R; T = (P + [0, 0, 1.75] - e['loc']) @ R; o = []
for i in range(len(m)):
    if F[i, 2] > -.5: continue
    u = .5 + k * T[i, 0] / -T[i, 2]; v0 = .5 - k * T[i, 1] / -T[i, 2] * 16 / 9; v1 = .5 - k * F[i, 1] / -F[i, 2] * 16 / 9
    if -.05 < u < 1.05 and v1 - v0 > .10: s = meta[int(m[i, 4])]; o.append((round(float(-F[i, 2]), 1), i, int(m[i, 4]), s['pose'], s['outfit']['hat'], s['outfit']['back'], 'arm' if s['outfit']['armour'] else 'CLOTH', 'u %.2f' % u, 'v %.2f-%.2f' % (v0, v1), tuple(np.round(m[i, :2], 2).tolist()), 'yaw %.2f' % m[i, 2]))
[print(*x) for x in sorted(o)[:26]]

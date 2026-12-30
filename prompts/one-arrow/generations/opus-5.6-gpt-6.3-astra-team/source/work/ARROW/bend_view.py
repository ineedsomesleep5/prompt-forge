"""how much of the arrow's bend the lens really sees (screen heights): bulge = largest distance of the shaft from the line point-nock"""
import sys; sys.path.insert(0, 'core')
import numpy as np, cam, arrow, path
A = np.array([1., 9 / 16])
def uv(p, f): r = cam.project(tuple(p), f); return np.array([r[0] * 16 / 9, r[1]])
for f in (98,100,102,104,106,108,110,112,114,116,118,120,122,124,126,128,130,132,135,138,142,146,150,160,170,180,190,200):
    S = np.linspace(0, 1, 21); P = np.array([uv(arrow.point(f, s, 0, 0), f) for s in S]); a, b = P[0], P[-1]; L = np.linalg.norm(a - b); ax = (a - b) / L; n = np.array([-ax[1], ax[0]]); k = (P - b) @ n; i = np.argmax(abs(k)); p = np.array(arrow.point(f, .5, 0, 0)); d = lambda v: (uv(p + np.array(v), f) - uv(p, f)) @ n * 100
    F = arrow.flex(f); print(f'{f} x {path.tip(f)[0]:6.2f} point {a[0]*9/16:.2f} {a[1]:.2f} nock {b[0]*9/16:5.2f} {b[1]:5.2f} length {L:.2f} | 1 m in Y {d((0,.01,0)):+.2f}  Z {d((0,0,.01)):+.2f} | bend y {F["y1"]*100:+.1f} z {F["z1"]*100:+.1f} cm -> bulge {100*k[i]:+.2f} % = {100*k[i]/L:+.1f} % of length')

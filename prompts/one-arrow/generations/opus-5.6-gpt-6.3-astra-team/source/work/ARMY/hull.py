"""outline of every kind of man, measured on the mesh: hull[kind, z, angle] = largest radius round the feet, z 0.9..2.1 in 3 cm steps, 72 angles. hull.py -- first last  -> data/hull_<first>.npz"""
import sys; sys.path[:0] = ['core']; from common import *; import numpy as np
a, b = [int(x) for x in args()[:2]]; NZ, NA = 40, 72; H = np.zeros((b - a, NZ, NA), 'f')
for i in range(a, b):
    with bpy.data.libraries.load(P(f"work/ARMY/data/sol_{i:03d}.blend")) as (x, y): y.meshes = [n for n in x.meshes if n.split(".")[0] == f"AS_{i:03d}_1"]
    me = y.meshes[0]; V = np.zeros(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); z = np.floor((V[:, 2] - .9) / .03).astype(int); k = (z >= 0) & (z < NZ); t = ((np.arctan2(V[:, 1], V[:, 0]) + np.pi) / (2 * np.pi) * NA).astype(int) % NA; np.maximum.at(H[i - a], (z[k], t[k]), np.hypot(V[k, 0], V[k, 1])); bpy.data.meshes.remove(me)
np.savez_compressed(P(f"work/ARMY/data/hull_{a:03d}.npz"), H=H, a=a); print("hull", a, b)

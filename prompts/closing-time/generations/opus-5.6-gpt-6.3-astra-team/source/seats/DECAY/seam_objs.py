"""objects of one section file at a frame: name, vertex count, visible flag, projected box in pixels. args: -- frame out.json"""
import bpy, sys, json, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; f = int(A[0]); s = bpy.context.scene; s.frame_set(f); cam = s.camera; M = np.array(cam.matrix_world.normalized().inverted()); k = cam.data.lens / 36 * 1920; D = {}
hid = lambda o: o.hide_render
for o in s.objects:
    if o.type not in {"MESH", "CURVE", "FONT"}: continue
    B = np.array([tuple(c) + (1,) for c in o.bound_box]) @ np.array(o.matrix_world).T; C = B @ M.T; z = -C[:, 2]; vis = z > .05; box = None
    if vis.any():
        if o.type == "MESH" and len(o.data.vertices):
            v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = np.c_[v.reshape(-1, 3), np.ones(len(v) // 3)] @ np.array(o.matrix_world).T @ M.T
        else: v = C
        zz = -v[:, 2]; q = zz > .05; px = 960 + v[q, 0] / zz[q] * k; py = 540 - v[q, 1] / zz[q] * k; w = (px > 0) & (px < 1920) & (py > 0) & (py < 1080)
        if w.any(): box = [int(px[w].min()), int(py[w].min()), int(px[w].max()), int(py[w].max()), int(w.sum())]
    D[o.name] = (len(o.data.vertices) if o.type == "MESH" else 0, bool(hid(o)), box)
json.dump(D, open(A[1], "w")); print("SEAM", f, len(D))

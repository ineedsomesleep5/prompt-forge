"""contact sheet: shaded cloth from the film camera.  hang_view.py NAME FRAME idx,idx,.. OUT"""
import sys, numpy as np, cv2; sys.path[:0] = ["core", "work/FIRE"]
sys.argv, av = sys.argv[:1], sys.argv[1:]
import warp as wp; wp.init()
from bk import *; wp.set_device("cpu")
O = np.load(f"cache/FIRE/banner_t/{av[0]}.npy", mmap_mode="r"); f = int(av[1]); W, HH = 480, 640; R = []
def rayshade(x, eye, M, half):
    ny, nz = x.shape[:2]; idx = np.arange(ny * nz).reshape(ny, nz); Q = np.stack((idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]), -1).reshape(-1, 4); tri = np.concatenate((Q[:, [0, 1, 2]], Q[:, [0, 2, 3]])).astype(np.int32); me = wp.Mesh(points=wp.array(x.reshape(-1, 3), dtype=wp.vec3), indices=wp.array(tri.ravel(), dtype=int)); o = wp.zeros((HH, W), dtype=wp.vec4); wp.launch(sh, (HH, W), [me.id, wp.vec3(*map(float, eye)), wp.mat33(*map(float, M.ravel())), half, W, HH, ny, nz, o]); return o.numpy()
@wp.kernel
def sh(mesh: wp.uint64, eye: wp.vec3, M: wp.mat33, half: F, W: int, H: int, ny: int, nz: int, out: wp.array2d(dtype=wp.vec4)):
    y, x = wp.tid(); d = wp.normalize(M @ wp.vec3((float(x) / float(W) - .5) * 2. * half, -(float(y) - .5 * float(H)) / float(W) * 2. * half, -1.)); q = wp.mesh_query_ray(mesh, eye, d, 60.)
    if q.result:
        n = q.normal
        if wp.dot(n, d) > 0.: n = -n
        b = q.face % ((ny - 1) * (nz - 1)); a = float(b / (nz - 1)) / float(ny - 1) * 1.03 - .66; c = float(b % (nz - 1)) / float(nz - 1) * 2.8 + .55; disc = .25
        if (a + .02) * (a + .02) + (c - 1.72) * (c - 1.72) < .0729: disc = .8
        e = wp.max(wp.dot(n, wp.normalize(wp.vec3(-.3, -.5, .8))), 0.) * .8 + wp.max(wp.dot(n, wp.normalize(wp.vec3(-.4, .6, -.6))), 0.) * .4 + .1; out[y, x] = wp.vec4(e * disc, e * disc, e * disc, 1.)
T = [int(a) for a in av[2].split(",")]; E0, M0, L0 = cam(f)
for k in T:
    x = np.asarray(O[k]).copy(); c = np.array((x[..., 0].mean(), -.05, 2.05)); fw = c - E0; fw /= np.linalg.norm(fw); r = np.cross(fw, (0, 0, 1)); r /= np.linalg.norm(r); M = np.stack((r, np.cross(r, fw), -fw), 1); a = rayshade(x, E0, M, .95 / np.linalg.norm(c - E0)); im = (np.clip(a[..., 0], 0, 1) ** .5 * 255).astype(np.uint8); im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR); im[a[..., 3] < .5] = (90, 70, 60); cv2.putText(im, f"{k}", (6, 24), 0, .7, (0, 200, 255), 2); R.append(im)
n = min(6, len(R)); R += [R[0] * 0] * (-len(R) % n); cv2.imwrite(av[3], np.vstack([np.hstack(R[i:i + n]) for i in range(0, len(R), n)]))

"""the hanging banner on the world clock: a moment of the cloth simulation work/FIRE/hang_c.py (seed 6), refined to the thread grid: small wrinkles, slit beside the burnt corner tie, hem that curls up where it burns.
parameters (yy, zz) = place on the flat cloth, metres; strike() = the threads the point meets"""
import os, numpy as np, ground, path; from scipy.ndimage import map_coordinates, spline_filter
XC = 51.78; WL, W2 = -.66, .37; TOP, BOT = 3.35, .55; HU, HV = -.080, 1.673; _D = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hang_d6.npz")); _X = _D["x"].astype(float); I0 = int(_D["i0"]); T470 = path.tw(470)
_S = [np.stack([spline_filter(x[..., c], order=3, mode="nearest") for c in range(3)]) for x in _X]; DX = .325          # the pole stands this much further on, so that the point meets the cloth at XC
def noise(u, v, s, seed, o=4): return ground.fbm(u / s + 31.7 * seed, v / s - 12.3 * seed, seed, o)
HOL = [(-.24, 2.02, .030, .6), (.20, 1.33, .070, 1.5), (-.33, 1.24, .085, .7), (-.02, 1.13, .050, 1.2), (.385, 1.52, .085, .55), (-.70, 1.55, .150, .6), (-.655, 2.42, .055, .5)]          # y, z, radius, height/width; the last three eat in from the edges
def slit(zz): return -.452 + .010 * np.sin(23 * zz) + .006 * np.sin(61 * zz + 1)
def burnt(yy, zz):
    """metres above the burnt edge (< 0 = burnt away)"""
    edge = BOT + .30 + .22 * noise(yy, zz * .3, .22, 7) + .06 * noise(yy, zz, .05, 8, 5) + .20 * np.clip((yy + .1) / .45, 0, 1); bd = zz - edge
    wy, wz = .055 * noise(yy, zz, .11, 12, 4), .075 * noise(yy, zz, .13, 13, 4)
    for hy, hz, hr, ha in HOL: bd = np.minimum(bd, np.hypot(yy - hy + wy, (zz - hz + wz) / ha) * min(1., ha) ** .5 - hr * (1 + .40 * noise(yy, zz, .035, 11, 4)))
    return bd
_C = {}
def shape(yy, zz, t):
    key = (yy.shape, float(yy.flat[0]), float(yy.flat[-1]))
    if key not in _C:
        bd = burnt(yy, zz); edge0 = BOT + .30 + .22 * noise(yy, zz * .3, .22, 7) + .20 * np.clip((yy + .1) / .45, 0, 1); hem = np.clip(1 - np.maximum(zz - edge0, 0) / .13, 0, 1); hole = np.clip(1 - np.maximum(bd, 0) / .035, 0, 1) * (zz - edge0 > .1); sl = slit(zz); top = np.clip((zz - 2.93) / .40, 0, 1); sd = yy - sl
        _C[key] = (np.stack(((yy - WL) / (W2 - WL) * (_X.shape[1] - 1), (zz - BOT) / (TOP - BOT) * (_X.shape[2] - 1))), .0065 * noise(yy, zz, .13, 3) + .0028 * noise(yy, zz, .045, 4) + .0012 * noise(yy, zz, .018, 5, 3), hem, hole, np.sign(sd) * np.exp(-np.abs(sd) / .07) * top, .6 + .8 * noise(yy, zz * .2, .16, 15))
    co, wr, hem, hole, so, cv = _C[key]; i = np.clip(309 - (T470 - min(t, T470)) * 120 - I0, 0, len(_S) - 1.001); a = int(i); u = i - a; P = [np.stack([map_coordinates(_S[k][c], co, order=3, mode="nearest", prefilter=False) for c in range(3)], -1) for k in (a, a + 1)]; x = P[0] * (1 - u) + P[1] * u
    d1, d2 = np.gradient(x, axis=0), np.gradient(x, axis=1); n = np.cross(d1, d2); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12; n *= -np.sign(n[..., :1].mean())          # n looks to the camera side
    h2 = hem ** 2; x = x + n * (wr + .052 * h2 * cv + .010 * hole ** 2 + .030 * so)[..., None]; x[..., 2] += .035 * h2 * cv; x[..., 0] += DX; return x

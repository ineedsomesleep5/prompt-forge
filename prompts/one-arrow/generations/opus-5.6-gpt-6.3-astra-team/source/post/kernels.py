"""LOOK: compiled loops of post/grade.py. Own module so that the numba cache has one name, however grade.py is started."""
import math, numpy as np, cv2
from numba import njit, prange

@njit(cache=True, fastmath=True, parallel=True)
def finish(a, g, A, B, vig, bright, con, toe, hue, sat, calm, warm, sh, hi, gr, gc, hdr, out):
    """film curve (ACES fit per channel in a slightly desaturated space = flames go orange > yellow > white like on film stock), split tone, grain. a linear, g noise"""
    H, W, _ = a.shape; mx = 255. if not hdr else 65535.
    for y in prange(H):
        dy = (y + .5 - H / 2) / (W / 2); p = np.zeros(3); t = np.zeros(3)
        for x in range(W):
            dx = (x + .5 - W / 2) / (W / 2); v = bright / (1 + vig * (dx * dx + dy * dy)) ** 2
            r, gg, b = a[y, x, 0] * v, a[y, x, 1] * v, a[y, x, 2] * v
            c0 = A[0, 0] * r + A[0, 1] * gg + A[0, 2] * b; c1 = A[1, 0] * r + A[1, 1] * gg + A[1, 2] * b; c2 = A[2, 0] * r + A[2, 1] * gg + A[2, 2] * b
            for i in range(3):
                q = max(0., c0 if i == 0 else c1 if i == 1 else c2)
                q = .18 * (q / .18 + 1e-7) ** con                                                     # contrast round mid grey, before the shoulder
                t[i] = max(0., (q * (q + .0245786) - .000090537) / (q * (.983729 * q + .4329510) + .238081))
            L0 = .2722 * t[0] + .6741 * t[1] + .0537 * t[2]
            for i in range(3): t[i] = L0 + (t[i] - L0) * hue
            for i in range(3): p[i] = B[i, 0] * t[0] + B[i, 1] * t[1] + B[i, 2] * t[2]
            ex = p[2] - 1.75 * p[1]                                                                 # small things lit only by the blue sky (flakes, snow on the arrow) went violet like a blue LED: no blue purer or redder than the dusk sky
            if ex > 0.: p[2] -= .85 * ex; p[1] += .16 * ex
            if p[2] > 1.9 * p[0] and p[2] > 1e-3:
                ex = (.28 * (p[2] - p[0]) - (p[1] - p[0])) * min(1., (p[2] / max(p[0], 1e-4) - 1.9) / .8)
                if ex > 0.: p[1] += .75 * ex; p[2] -= .6 * ex
            L = max(0., .2126 * p[0] + .7152 * p[1] + .0722 * p[2]); s = sat
            if p[2] > p[0]: s *= 1 - calm * min(1., (p[2] - p[0]) / (p[2] + 1e-4) * 1.5)
            else: s *= 1 + warm * min(1., max(0., (p[0] - p[2]) / (p[0] + 1e-4) - .45) * 2.2)          # flames and firelight keep their orange (measured: 205/124/43)
            e = 1.055 * max(L, .0) ** (1 / 2.4) - .055 if L > .0031308 else 12.92 * L                  # display luma 0..1
            ws = (1 - min(1., e / .60)) ** 1.4; wh = min(1., max(0., (e - .55) / .4)); amp = gr * (.35 + 2.1 * math.sqrt(max(e, 0.) + .01) * max(0., 1 - e) ** .8)
            for i in range(3):
                z = max(0., L + (p[i] - L) * s) * (1 + (sh[i] - 1) * ws + (hi[i] - 1) * wh)
                z = 1.055 * min(z, 4.) ** (1 / 2.4) - .055 if z > .0031308 else 12.92 * z
                z = toe[i] + z * (1 - toe[i]); z += amp * (g[y, x, 0] + gc * g[y, x, 1 + i])
                if z > .94: z = .94 + (z - .94) / (1 + (z - .94) / .06)                               # last highlight never a hard 255
                out[y, x, 2 - i] = min(mx, max(0., z * mx + .5))

@njit(cache=True, fastmath=True, parallel=True)
def despeckle(a, k, out):
    """a pixel may be at most k times its 2nd brightest neighbour + a floor (render noise is ONE hot pixel, a glint is two or more)"""
    H, W, _ = a.shape
    for y in prange(H):
        for x in range(W):
            L = max(a[y, x, 0], a[y, x, 1], a[y, x, 2]); f = 1.0
            if L > .3 and 0 < y < H - 1 and 0 < x < W - 1:
                m1 = m2 = 0.0
                for j in range(-1, 2):
                    for i in range(-1, 2):
                        if i or j:
                            q = max(a[y + j, x + i, 0], a[y + j, x + i, 1], a[y + j, x + i, 2])
                            if q > m1: m2 = m1; m1 = q
                            elif q > m2: m2 = q
                lim = k * m2 + .10
                if L > lim: f = lim / L
            for c in range(3): out[y, x, c] = a[y, x, c] * f

def calm(m, rgb, k):
    """the Mist pass is not denoised: in blurred backgrounds it is grainy. Guided by the clean picture (log luminance), edges stay where the picture has them"""
    r = max(3, int(round(9 * k))) | 1; bx = lambda x: cv2.blur(x, (r, r), borderType=cv2.BORDER_REPLICATE); g = np.log(rgb @ np.float32([.3, .5, .2]) + .02) * .25
    m = np.clip(m, 0, 1).astype(np.float32); a, b = bx(g), bx(m); c = (bx(g * m) - a * b) / (bx(g * g) - a * a + 6e-5); return np.clip(bx(c) * g + bx(b - c * a), 0, 1)

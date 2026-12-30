"""LOOK: steadies the slow boiling that a denoiser leaves (soft blotches that crawl), before the grade adds grain.   Owner: LOOK
Neighbour frames are moved onto this one (optical flow on log brightness); where they agree up to a few per cent, only the SOFT difference is taken over.
Where they disagree (fine texture, flakes, sparks, edges, anything the flow missed) the weight is zero, so nothing smears, ghosts or loses detail.
steady(rgb, [neighbours rgb], amount=1, tol=.28) -> rgb      linear light, before haze"""
import cv2, numpy as np
E = .012
def prep(rgb):
    """log2 picture and the 8 bit half-size grey the flow works on"""
    l = cv2.log(rgb + np.float32(E)) * np.float32(1.4427); g = cv2.resize(l.mean(-1), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    return l, cv2.GaussianBlur(np.clip((g + 6.4) * 30, 0, 255), (0, 0), .8).astype(np.uint8)
_D = {}
def flow(a, b):
    d = _D.get("d")
    if d is None: d = _D["d"] = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); d.setFinestScale(1)
    return cv2.GaussianBlur(d.calc(a, b, None), (0, 0), 2.5)
def steady(c, N, amount=1., tol=.28):
    """c, N: results of prep()"""
    L, G = c; h, w = L.shape[:2]; k = h / 1080.; yy, xx = np.mgrid[:h, :w].astype(np.float32); num = np.zeros_like(L); den = np.ones((h, w), np.float32)
    for l, g in N:
        f = cv2.resize(flow(G, g), (w, h), interpolation=cv2.INTER_LINEAR) * 2; mx, my = xx + f[..., 0], yy + f[..., 1]
        d = cv2.remap(l, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - L; e = np.abs(d).max(-1)
        e = np.maximum(cv2.GaussianBlur(e, (0, 0), 2.2 * k + .5), .55 * cv2.dilate(e, np.ones((3, 3), np.uint8)))
        q = np.exp(-(e / tol) ** 2) * ((mx >= 0) & (mx < w) & (my >= 0) & (my < h)); q = cv2.GaussianBlur(q.astype(np.float32), (0, 0), 1.5 * k + .4)
        num += cv2.GaussianBlur(d, (0, 0), 1.6 * k + .2) * q[..., None]; den += q
    return np.maximum(cv2.exp((L + num / den[..., None] * np.float32(amount)) * np.float32(.693147)) - np.float32(E), 0)

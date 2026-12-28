"""The shape of the great wave at film frame 1 (second 0), made from cross-sections along the hall: at the picture a finished barrel, towards us it is still breaking, the shoulder in front is unbroken.
D = metres out of the wall.  inside(P) -> signed distance (negative = water)"""
import numpy as np
PX = .05; X0, X1, ZB, ZT = -10., 10., -3., 20.5; NW, NH = int((X1-X0)/PX), int((ZT-ZB)/PX)
def spline(p, n=24):
    """closed Catmull-Rom through the points"""
    p = np.array(p, float); m = len(p); o = []
    for i in range(m):
        a, b, c, d = p[(i-1) % m], p[i], p[(i+1) % m], p[(i+2) % m]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.concatenate(o)
# outline clockwise: outer left side up, crest, lip outside down to the edge, then inside of the barrel back to the foot, trough, right hump
SEC = {
 -8.: [(-6.3, 2.3), (-6.3, 7), (-5.2, 10.2), (-2.5, 11.3), (1.0, 11.3), (3.8, 10.4), (5.3, 8.6), (5.7, 6.9), (5.1, 7.4), (4.1, 8.9), (2.1, 9.7), (-.4, 9.2), (-2.0, 7.6), (-2.6, 5.9), (-1.7, 4.4), (.5, 3.8), (2.9, 4.0), (4.6, 4.9), (5.6, 4.6), (5.7, 2.3), (-.3, 2.2)],
 0.: [(-6.4, 2.3), (-6.4, 7), (-5.3, 10.3), (-2.5, 11.5), (1.0, 11.5), (3.8, 10.6), (5.4, 8.6), (5.8, 6.6), (5.1, 7.2), (4.1, 9.0), (2.1, 9.9), (-.4, 9.3), (-2.0, 7.6), (-2.6, 5.8), (-1.7, 4.3), (.5, 3.6), (2.9, 3.8), (4.6, 4.7), (5.6, 4.3), (5.7, 2.3), (-.3, 2.2)],
 3.2: [(-6.7, -.8), (-6.7, 6.5), (-5.2, 12.1), (-2.8, 15.4), (.8, 16.0), (4.0, 14.4), (5.5, 11.2), (5.5, 7.6), (4.8, 8.6), (3.8, 11.5), (1.8, 13.1), (-.4, 12.3), (-2.2, 9.5), (-2.8, 6.3), (-2.1, 3.9), (-.1, 2.7), (2.8, 2.5), (4.5, 2.7), (5.6, 1.8), (5.8, -.8), (-.5, -.9)],
 6.4: [(-6.9, -.8), (-6.6, 6.6), (-5.1, 13.2), (-2.8, 17.8), (.4, 19.4), (3.5, 18.4), (5.3, 15.6), (5.7, 12.0), (4.7, 13.2), (3.5, 15.5), (1.3, 16.3), (-1.0, 14.9), (-2.7, 11.3), (-3.2, 6.9), (-2.7, 3.7), (-1.1, 1.8), (.8, 1.0), (2.5, .55), (3.6, .1), (3.9, -.8), (-.5, -.9)],
 8.2: [(-7.1, -.8), (-6.8, 5.4), (-5.4, 11.3), (-3.7, 16.0), (-1.2, 18.6), (1.6, 18.8), (3.6, 17.2), (4.4, 15.0), (3.3, 15.7), (1.6, 16.6), (-.7, 15.4), (-2.3, 12.8), (-3.4, 8.8), (-3.6, 5.2), (-3.0, 2.6), (-1.8, 1.1), (-.4, .4), (.9, .1), (1.6, -.2), (1.8, -.8), (-1, -.9)],
 9.6: [(-7.3, -.8), (-7.0, 4.0), (-6.2, 7.8), (-5.0, 10.9), (-3.4, 12.7), (-1.9, 12.9), (-.8, 12.1), (-1.2, 11.3), (-2.7, 9.9), (-3.5, 8.4), (-4.0, 6.3), (-4.1, 4.2), (-3.7, 2.4), (-2.8, 1.2), (-1.5, .5), (0., .2), (1.4, 0.), (2.3, -.2), (2.6, -.4), (2.6, -.8), (-.6, -.9)],
 10.7: [(-7.5, -.8), (-7.5, 2.0), (-7.3, 3.4), (-6.8, 4.3), (-6.1, 4.5), (-5.5, 4.1), (-5.0, 3.4), (-4.8, 2.9), (-4.6, 2.4), (-4.4, 2.0), (-4.1, 1.5), (-3.7, 1.1), (-3.2, .7), (-2.5, .4), (-1.9, .2), (-1.2, 0), (-.6, -.2), (0, -.3), (.3, -.5), (.3, -.8), (-2.5, -.9)],
 11.7: [(-7.7, -.8), (-7.7, -.6), (-7.6, -.5), (-7.4, -.5), (-7.3, -.5), (-7.1, -.5), (-7.0, -.5), (-6.8, -.5), (-6.6, -.5), (-6.5, -.5), (-6.3, -.5), (-6.2, -.5), (-6.0, -.5), (-5.8, -.5), (-5.7, -.5), (-5.5, -.5), (-5.4, -.5), (-5.2, -.5), (-5.1, -.6), (-5.1, -.8), (-6.4, -.9)]}
for _k in (3.2, 6.4, 8.2, 9.6, 10.7): SEC[_k] = [(x, z if z > -.45 else z-.7) for x, z in SEC[_k]]
_K = sorted(SEC);
def _outline(D):
    """the same point of every section belongs together: the outline is blended, not the filled shape"""
    P = np.array([SEC[k] for k in _K], float); D = min(max(D, _K[0]), _K[-1]); i = min(len(_K)-2, max(k for k in range(len(_K)) if _K[k] <= D)); h = _K[i+1]-_K[i]; u = (D-_K[i])/h
    sl = lambda j: (P[min(len(_K)-1, j+1)]-P[max(0, j-1)])/(_K[min(len(_K)-1, j+1)]-_K[max(0, j-1)]); a, b = sl(i), sl(i+1); return (2*u**3-3*u*u+1)*P[i]+(u**3-2*u*u+u)*h*a+(3*u*u-2*u**3)*P[i+1]+(u**3-u*u)*h*b
DS = np.arange(-8, 11.76, .25); _V = None
def volume():
    global _V
    if _V is None:
        L = []; f = __file__.replace("sculpt.py", "data/sculpt.npy")
        if __name__ != "__main__": _V = np.load(f); return _V                   # Blender's python has no scipy: python sculpt.py writes the volume
        from scipy.ndimage import distance_transform_edt as edt; import cv2
        for D in DS:
            q = spline(_outline(D)); im = np.zeros((NH, NW), np.uint8); cv2.fillPoly(im, [np.round(np.stack([(q[:, 0]-X0)/PX, (q[:, 1]-ZB)/PX], 1)*16).astype(np.int32)], 1, shift=4); L.append((edt(im == 0)-edt(im > 0)).astype(np.float32)*PX)
        from scipy.ndimage import gaussian_filter as gf; _V = gf(np.stack(L), (.8, .06/PX, .06/PX), mode='nearest'); np.save(f, _V)
    return _V
def sdf(x, D, z):
    v = volume(); n = v.shape; q = []
    for c, m in (((D-DS[0])/.25, n[0]), ((z-ZB)/PX-.5, n[1]), ((x-X0)/PX-.5, n[2])): c = np.clip(c, 0, m-1.001).astype(np.float32); i = c.astype(np.int32); q.append((i, c-i))
    (i, a), (j, b), (k, c) = q; o = 0
    for p in (0, 1):
        for r in (0, 1):
            for s in (0, 1): o = o+v[i+p, j+r, k+s]*(a if p else 1-a)*(b if r else 1-b)*(c if s else 1-c)
    return o
if __name__ == "__main__":      # quick picture of the shape from the camera of frame 1, with torch
    import json, sys, torch
    C = json.load(open("data/cam_hall.json"))["1"]; M = np.array(C["m"]); f = C["lens"]/36*675; W, H = 540, 675; u, v = np.meshgrid(np.arange(W)+.5-W/2, H/2-np.arange(H)-.5); d = np.stack([u/f, v/f, -np.ones_like(u)], -1)@M[:3, :3].T; d /= np.linalg.norm(d, axis=-1, keepdims=True); o = M[:3, 3]; vol = torch.tensor(volume())[None, None]
    def S(p): g = torch.stack([(p[..., 0]-X0)/(X1-X0)*2-1, (p[..., 2]-ZB)/(ZT-ZB)*2-1, (-p[..., 1]-DS[0])/(DS[-1]-DS[0])*2-1], -1); return torch.nn.functional.grid_sample(vol, g[None, None].float(), align_corners=False, padding_mode="border")[0, 0, 0]
    d = torch.tensor(d); o = torch.tensor(o); t = torch.full((H, W), 6., dtype=torch.float64)
    for i in range(150): p = o+d*t[..., None]; t = t+(S(p).double()*.7).clamp(-.2, 1.5)*(p[..., 1] < 0)
    p = o+d*t[..., None]; hit = (S(p) < .06) & (p[..., 1] < 0) & (p[..., 2] > 0); e = .08; n = torch.stack([S(p+torch.tensor(q))-S(p-torch.tensor(q)) for q in ((e, 0, 0), (0, e, 0), (0, 0, e))], -1); n = n/n.norm(dim=-1, keepdim=True); l = (n@torch.tensor((.45, -.55, .7)).float()).clamp(0, 1); l2 = (n@torch.tensor((-.7, -.5, .1)).float()).clamp(0, 1); im = torch.where(hit, .12+.7*l+.2*l2, torch.tensor(.05)); from PIL import Image, ImageDraw
    a = Image.open("../../final/frames/f_0001.png").convert("RGB").resize((540, 675)); b = np.asarray(a).astype(float)*.55; h_ = hit.numpy()[..., None]; b = b*(1-h_)+im.numpy()[..., None]*np.array([200, 225, 235])*h_; b = Image.fromarray(b.clip(0, 255).astype(np.uint8)); Mi = np.linalg.inv(M); g = ImageDraw.Draw(b)
    def pr(x, D, z): q = Mi[:3, :3]@np.array((x, -D, z))+Mi[:3, 3]; return (270+q[0]/-q[2]*f, 337.5-q[1]/-q[2]*f)
    for x0, x1, z0, z1 in ((-8.3, 8.3, 1.1, 13.2), (-7, 7, 2.4, 11.9)): g.line([pr(x0, .3, z0), pr(x1, .3, z0), pr(x1, .3, z1), pr(x0, .3, z1), pr(x0, .3, z0)], fill=(255, 210, 0), width=2)
    b.resize((1080, 1350)).save("tests/sculpt.png")

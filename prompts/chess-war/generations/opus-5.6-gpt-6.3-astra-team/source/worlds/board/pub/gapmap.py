"""map of the glowing channels between the clouds of the night sea, seen from above: cache/gap.npy, 1024 x 1024 over 820 x 820 units. 1 = open"""
import numpy as np, sys
N, W = 1024, 820.
def vn(x, y, seed):
    g = np.random.default_rng(seed).random((256, 256)).astype(np.float32); i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x-i, y-j; u, v = u*u*u*(u*(u*6-15)+10), v*v*v*(v*(v*6-15)+10); t = lambda a, b: g[a & 255, b & 255]
    return (t(i, j)*(1-u)+t(i+1, j)*u)*(1-v)+(t(i, j+1)*(1-u)+t(i+1, j+1)*u)*v-.5
def fbm(x, y, o, seed, r=.6): return sum(vn(x*2**k+k*17.3, y*2**k+k*9.1, seed+k)*r**k for k in range(o))
def make(seed=5, cell=66., wmin=1.0, wmax=6.4):
    a = (np.arange(N)+.5)/N*W-W/2; X, Y = np.meshgrid(a, a); X, Y = X.astype(np.float32), Y.astype(np.float32); x, y = X+30*fbm(X*.040, Y*.040, 4, seed), Y+30*fbm(X*.040, Y*.040, 4, seed+20); g = np.random.default_rng(seed); k = int(W/cell)+4; P = [((i-k/2+g.random())*cell, (j-k/2+g.random())*cell) for i in range(k+1) for j in range(k+1)]; P = np.array(P, np.float32)
    f1 = np.full(X.shape, 1e9, np.float32); i1 = np.zeros(X.shape, np.int32)
    for q, (px, py) in enumerate(P): d = (x-px)**2+(y-py)**2; m = d < f1; f1[m] = d[m]; i1[m] = q
    e = np.full(X.shape, 1e9, np.float32); p1 = P[i1]
    for q, (px, py) in enumerate(P):
        dx, dy = px-p1[..., 0], py-p1[..., 1]; l = np.sqrt(dx*dx+dy*dy); ok = (l > 1e-3) & (l < cell*4)
        if ok.any(): h = np.where(ok, ((p1[..., 0]+px)/2-x)*dx/np.maximum(l, 1e-3)+((p1[..., 1]+py)/2-y)*dy/np.maximum(l, 1e-3), 1e9); e = np.minimum(e, h)
    s = lambda a, b, v: (lambda t: t*t*(3-2*t))(np.clip((v-a)/(b-a), 0, 1)); wide = wmin+(wmax-wmin)*s(-.02, .26, fbm(X*.0125, Y*.0125, 2, seed+40, .5)); e = e+fbm(X*.30, Y*.30, 4, seed+60, .6)*3.; return 1-s(.25*wide, wide*1.15, e)
if __name__ == "__main__":
    G = make(*[t(v) for t, v in zip((int, float, float, float), sys.argv[1:])]); np.save("cache/gap.npy", G.astype(np.float32)); from PIL import Image, ImageDraw; im = Image.fromarray((G[::-1]*255).astype(np.uint8)).resize((1024, 1024), 3); c = lambda x, y: ((x+410)/820*1024, (410-y)/820*1024); d = ImageDraw.Draw(im); d.rectangle([*c(-40, 40), *c(40, -40)], outline=160); d.rectangle([*c(-100, 92), *c(100, -145)], outline=90); im.save("tests/kn/gap.jpg"); print("open %.3f" % G.mean())

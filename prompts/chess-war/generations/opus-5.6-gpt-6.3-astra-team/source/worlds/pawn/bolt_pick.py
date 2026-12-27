"""quick 2D look at candidate bolts (no Blender): seeds side by side, as seen at frame 183"""
import numpy as np, re, ast
from PIL import Image, ImageDraw
src = open('pn_fx.py', encoding='utf8').read(); a = src.index('def bolt(rng'); b = src.index('def bolt_mesh'); unit = lambda v: np.asarray(v, float)/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-9); ns = dict(np=np, unit=unit); exec(src[a:b], ns); bolt = ns['bolt']
loc = np.array([-190., -66., 3.]); look = np.array([-187.7, 52., 24.]); f = 760.
z = unit(look-loc); x = unit(np.cross(z, [0, 0, 1.])); y = np.cross(x, z); im = Image.new('RGB', (6*360, 2*450), (12, 12, 30)); d = ImageDraw.Draw(im)
def pr(P): q = np.asarray(P)-loc; w = q@z; return np.stack([540+q@x/w*f, 675-q@y/w*f], -1)
for s in range(12):
    ox, oy = (s % 6)*360, (s//6)*450; king = pr([[0, 6000, 0], [0, 6000, 3560], [-2000, 6000, 0], [-2000, 6000, 3200]])/3
    for i in (0, 2): d.line([tuple(king[i]+[ox, oy]), tuple(king[i+1]+[ox, oy])], fill=(90, 50, 30), width=24)
    for P, r, t0, t1 in bolt(np.random.default_rng([105,111,112,114,117,120,121,123,130,131,132,133][s]), (-1900, 7900, 13000), (-1050, 7900, 0), 4.6, jag=.085):
        q = pr(P)/3; q = q[(q[:, 0] > 0) & (q[:, 0] < 360) & (q[:, 1] > 0) & (q[:, 1] < 450)]+[ox, oy]
        if len(q) > 1: d.line([tuple(p) for p in q], fill=(235, 235, 255), width=2 if r > 4 else 1)
    d.text((ox+4, oy+4), str([105,111,112,114,117,120,121,123,130,131,132,133][s]), fill=(255, 200, 0))
im.save('tests/bolts.png')

"""card_view.py OUT ITEM f,f,f : both slices of a baked fire in roughly its film colours"""
import sys; sys.path[:0] = ['work/FIRE']; import exr, numpy as np; from PIL import Image
o = []
for f in map(int, sys.argv[3].split(',')):
    bg = np.array((.02, .025, .04)); c = None
    for s in (0, 1):
        try: a = exr.read(f'cache/FIRE/{sys.argv[2]}/s{s}_{f:04d}.exr')
        except FileNotFoundError: continue
        a = a[0] if isinstance(a, tuple) else a
        if a.shape[0] < 9: continue
        fl, sm, sk, al = [a[..., i] for i in range(4)]; e = np.stack((fl ** 2.1 * 9.5 + sm * .6 + sk * .15, fl ** 2.1 * 9.5 * .38 + sm * .3 + sk * .17, fl ** 2.1 * 9.5 * .07 + sm * .1 + sk * .22), -1)
        if c is None: c = np.zeros(e.shape) + bg
        if c.shape == e.shape: c = e + (1 - al[..., None]) * c
        print(f, s, a.shape, round(float(fl.max()), 2))
    im = Image.fromarray((np.clip(c / (1 + c * .6), 0, 1) ** .45 * 255).astype('uint8')); im.thumbnail((620, 460)); o.append(im)
W = sum(i.size[0] for i in o); c = Image.new('RGB', (W, 460)); x = 0
for i in o: c.paste(i, (x, 0)); x += i.size[0]
c.save(sys.argv[1])

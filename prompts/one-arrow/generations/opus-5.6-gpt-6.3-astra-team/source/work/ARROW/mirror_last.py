"""picture in the upper flat of the last shot: U 0 (point) .. 1 (neck), V 0 (ridge) .. 1 (edge).  His dark iron mask near the point, behind it the burning field, far out of focus. No figures.
-> publish/tex/ARROW/mirror_last.exr"""
import os, sys; sys.path.insert(0, 'work/ARROW'); import numpy as np, cv2, OpenEXR, steelnp as S
W, H = 1536, 512; bl = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
m = S.rd('work/ARROW/m3a.exr'); h, w = m.shape[:2]; f = cv2.resize(m[int(.30 * h):int(.86 * h), int(.20 * w):int(.80 * w)], (W, H), interpolation=cv2.INTER_AREA); f = np.minimum(f, 9.); f = .55 * bl(f, 26) + .45 * bl(f, 70)      # flames as big soft lights
Y, X = np.mgrid[0:H, 0:W].astype('f4'); X /= W; Y /= H; f = f * (.55 + .9 * S.noise(X * 5, Y * 2.2, 21, 2))[..., None] * np.array([.55, .82, 1.])      # bgr: deeper, redder
k = cv2.resize(S.rd('stills/CATCH/F_full_0776.exr'), (1920, 1080), interpolation=cv2.INTER_AREA); k = k[330:1000, 830:1640][:, ::-1]; k = cv2.resize(k, (int(.62 * W), H), interpolation=cv2.INTER_AREA); k = cv2.erode(np.minimum(k, .5), np.ones((17, 17), 'u1')); yy, xx = np.mgrid[0:H, 0:k.shape[1]]; k = k * (1 - .9 * np.exp(-(((xx - 500) / 75.) ** 2 + ((yy - 155) / 40.) ** 2) ** 2))[..., None].astype('f4') + .004; k = bl(k, 6.)      # the mask, mirrored; the eye stays hidden in the dark
g = k.mean(-1, keepdims=True); k = (g * .75 + k * .25) * 1.5; mask = np.zeros((H, W, 3), 'f4') + k.mean((0, 1)); mask[:, :k.shape[1]] = k; edge = .46 + .050 * np.exp(-((Y - .16) / .13) ** 2) + .075 * np.exp(-((Y - .72) / .17) ** 2) - .03 * Y
a = S.ss(-.075, .075, X - edge)[..., None]; rim = np.exp(-((X - edge) / .030) ** 2)[..., None] * np.array([.10, .32, .95]) * (.25 + .9 * S.noise(X * 0, Y * 6, 23, 2))[..., None]; o = mask * (1 - a) + f * a * .55 + rim * .35 * (1 - a * .6)
o = o.astype('f4')
with OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGB": np.ascontiguousarray(o[::-1][..., ::-1].astype('f2'))}) as q: q.write('publish/tex/ARROW/mirror_last.exr.tmp')
os.replace('publish/tex/ARROW/mirror_last.exr.tmp', 'publish/tex/ARROW/mirror_last.exr'); t = lambda x: np.clip((x * 1.3 * (2.51 * x * 1.3 + .03)) / (x * 1.3 * (2.43 * x * 1.3 + .59) + .14), 0, 1) ** (1 / 2.2) * 255; cv2.imwrite('stills/ARROW/mirror_last.png', t(o)); print(o.mean((0, 1)), o.max())

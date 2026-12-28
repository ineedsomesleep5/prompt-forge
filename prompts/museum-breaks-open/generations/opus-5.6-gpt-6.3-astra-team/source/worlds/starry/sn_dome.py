"""the rest of the sky, all round: fisheye map (zenith in the middle, 105 deg at the rim) with invented swirls in the same hand. -> tex/dome_lic.png, dome_base.exr, dome_shift.exr      python sn_dome.py <size>"""
import sys, numpy as np, cv2, sn_exr
import sn_sky as SK
cv2.setNumThreads(4); T = SK.R+r"\tex"; N = 900; WD = int(sys.argv[1]); r = np.random.default_rng(6); g = np.linspace(-1, 1, N); X, Y = np.meshgrid(g, g); D = np.hypot(X, Y)+1e-6        # y down
wx, wy = .55-Y*1.0*(D < 9)+.25*np.sin(Y*7+X*3), X*1.0+.30*np.sin(X*6-Y*4); B = np.zeros_like(X); V = []
while len(V) < 13:
    a, b = r.uniform(-.85, .85, 2)
    if np.hypot(a, b) < .88 and all(np.hypot(a-c, b-d) > .34 for c, d, _ in V) and not (abs(a) < .32 and -.95 < b < -.15): V.append((a, b, r.uniform(.07, .15)))
for a, b, q in V:
    x, y = X-a, Y-b; d = np.hypot(x, y)+1e-4; w = 3.4*(d/q)*np.exp(1-d/q); wx += (-y/d-.2*x/d)*w; wy += (x/d-.2*y/d)*w; B += np.exp(-(d/(q*1.75))**4)*r.uniform(.6, 1.)
m = np.hypot(wx, wy)+1e-6; vx, vy = (wx/m).astype(np.float32), (wy/m).astype(np.float32); n1 = SK.norm(SK.lic(*SK.double(vx, vy), SK.noise(512, 14., 5), N, N, 60, 1.5, 1.)); base = np.clip(.42*B+.30+.15*n1, .06, 1.05)*np.clip((1.02-D)/.08, 0, 1)
def shift(sg, n=24, h=.05):
    I, J = np.meshgrid(np.arange(N, dtype=np.float32), np.arange(N, dtype=np.float32)); a, b = I.copy(), J.copy()
    for _ in range(n): u, w = cv2.remap(vx, a, b, 1, borderMode=1), cv2.remap(vy, a, b, 1, borderMode=1); q = np.hypot(u, w)+1e-3; a, b = a+sg*h/n*(N-1)/2*u/q, b+sg*h/n*(N-1)/2*w/q
    return (a-I)/(N-1), -(b-J)/(N-1)
a, b = shift(-1), shift(1); sn_exr.write(T+r"\dome_shift.exr", {"R": a[0], "G": a[1], "B": b[0], "A": b[1]}); ye = np.clip(SK.norm(cv2.GaussianBlur(r.standard_normal((N, N)).astype(np.float32), (0, 0), 60))-.7, 0, 1); sn_exr.write(T+r"\dome_base.exr", {"R": base, "G": ye, "B": 0*base, "A": base*0+1})
S = SK.layers(WD, vx, vy, seed=100, turb=1.); o = np.stack([np.clip(s/7+.5, 0, 1) for s in (S[2], S[1], S[0])], -1); cv2.imwrite(T+r"\dome_lic.png", (o*255+.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2])
import sn_tone; q = 900; f = lambda k: cv2.resize(k.astype(np.float32), (q, q), interpolation=cv2.INTER_AREA); L, _ = sn_tone.tone([f(s) for s in S], f(base), np.dstack([f(ye)*.5, f(ye)*.5, 0*f(ye)])); cv2.imwrite(SK.W+r"\dome.jpg", (sn_tone.view(L*1.5)[..., ::-1]*255).astype(np.uint8))

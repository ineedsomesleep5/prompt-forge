"""Paints common/decay_maps/ground.exr and food.exr: R depth in mm (above 0 = water), G dust, B damp, A silt. Run: bl.py build DECAY floor_maps.py"""
import sys, os, json, math
sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, numpy as np, ct
OUT = ct.COMMON + "/decay_maps"

def field(shape, px, length, seed, aniso=(1, 1)):
    """smooth gaussian noise, std 1, features of about `length` metres"""
    rng = np.random.default_rng(seed); n = rng.standard_normal(shape); fy = np.fft.fftfreq(shape[0], px)[:, None]; fx = np.fft.rfftfreq(shape[1], px)[None]
    k = np.exp(-((fx * length * aniso[0]) ** 2 + (fy * length * aniso[1]) ** 2) * 3.2); r = np.fft.irfft2(np.fft.rfft2(n) * k, shape); return (r - r.mean()) / r.std()
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def paint(name, x0, x1, y0, y1, W, puddles, wetzones, z, seed, base, streams=()):
    px = (x1 - x0) / W; H = int(round((y1 - y0) / px / 8) * 8); X, Y = np.meshgrid(x0 + (np.arange(W) + .5) * px, y0 + (np.arange(H) + .5) * (y1 - y0) / H); sh = (H, W)
    n1, n2, n3, n4 = (field(sh, px, l, seed + i) for i, l in enumerate((5.0, 1.7, .62, .22)))
    rough = n1 * 1.5 + n2 * 2.0 + n3 * .85 + n4 * .28
    depth = np.full(sh, base, float) + rough * 1.15
    for i, (pid, cx, cy, hx, hy) in enumerate(puddles):
        wx, wy = field(sh, px, 1.5, seed + 40 + i), field(sh, px, .9, seed + 70 + i); dx = (X - cx + wx * .22 * min(hx, 2)) / hx; dy = (Y - cy + wy * .20 * hy) / hy
        r = np.sqrt(dx * dx + dy * dy); bowl = 7.5 * (1 - r ** 1.7) + rough * .75 + .4                       # mm, zero near r = 1
        s = 1.6; m = np.maximum(depth, bowl); depth = m + s * np.log(np.exp((depth - m) / s) + np.exp((bowl - m) / s)) - 0.0 * s
    # streams: chains of (x, y, radius) that follow the falls of the floor. Broken where the radius goes to 0
    wx, wy = field(sh, px, 2.2, seed + 90) * .26 + field(sh, px, .7, seed + 91) * .13, field(sh, px, 1.8, seed + 92) * .24 + field(sh, px, .6, seed + 93) * .12; near = np.full(sh, 99.0); U, Q = X + wx, Y + wy
    for ch in streams:
        for (ax, ay, ar), (bx, by, br) in zip(ch, ch[1:]):
            ux, uy = bx - ax, by - ay; h = np.clip(((U - ax) * ux + (Q - ay) * uy) / (ux * ux + uy * uy + 1e-9), 0, 1); d = np.hypot(U - ax - h * ux, Q - ay - h * uy); rr = np.maximum(ar + (br - ar) * h, .02)
            bowl = 5.0 * np.minimum(rr / .5, 1.3) * (1 - (d / rr) ** 1.5) + (n1 * .5 + n2 * 1.5 + n3 * 1.25 + n4 * .35) + .3; near = np.minimum(near, d - rr); bowl = np.where(d > rr * 3.5, -12, bowl)
            depth = np.maximum(depth, bowl)
    depth = np.maximum(depth, -2.6 + (n2 * 1.5 + n3 * 1.5 + n4 * .4) - 6 * np.clip(near / 1.1, 0, 2) ** 1.5)      # satellite pools beside the streams
    damp = np.zeros(sh); leak = np.zeros(sh)
    for (cx, cy, hx, hy, a) in wetzones:
        r = np.sqrt(((X - cx) / hx) ** 2 + ((Y - cy) / hy) ** 2) + n2 * .10 + n3 * .05; damp = np.maximum(damp, a * sst(1.15, .55, r)); leak = np.maximum(leak, sst(1.4, .8, r))
    damp = np.clip(damp * (.55 + .45 * sst(-.9, .7, n2 + n3 * .5)), 0, 1)
    # dust: thick where nobody and no water went (along the walls), washed thin where rain ran, drifted against the shop fronts
    wall = np.zeros(sh)
    if name == "ground":
        ax, ay = np.abs(X - ct.COURT_C[0]), np.abs(Y); octd = ct.COURT_AP - np.maximum(np.maximum(ax, ay), (ax + ay) / math.sqrt(2)); wall = sst(1.7, .1, np.maximum(octd, 6.0 - ay) + n3 * .12)
    gal = sst(3.3, 4.6, np.abs(Y)) * (X > 5) if name == 'ground' else 0; damp = damp * (1 - .7 * gal); dust = np.clip(.62 + .26 * gal + .13 * n1 + .10 * n2 + .07 * n3 + .35 * wall - .38 * leak * (1 - wall), .08, 1.1)
    flood = sst(-6.5, -2.0, depth); silt = np.clip(flood * (.42 + .22 * n2 + .12 * n3), 0, .9) * sst(-.2, -1.2, depth) + sst(1.0, 5.0, depth) * .15
    img = np.stack([depth, dust, damp, np.clip(silt, 0, 1)], -1).astype(np.float32)
    im = bpy.data.images.new(name, W, H, alpha=True, float_buffer=True, is_data=True); im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(img.ravel()); im.file_format = "OPEN_EXR"
    os.makedirs(OUT, exist_ok=True); p = f"{OUT}/{name}.exr"; s = bpy.context.scene.render.image_settings; s.file_format = "OPEN_EXR"; s.color_mode = "RGBA"; s.color_depth = "16"; s.exr_codec = "ZIP"
    im.save_render(p) if False else im.save(filepath=p)
    json.dump(dict(x0=x0, x1=x1, y0=y0, y1=y1, w=W, h=H, z=z), open(f"{OUT}/{name}.json", "w")); np.save(f"{OUT}/{name}.npy", img.astype(np.float16))
    c = np.zeros((H, W, 4), np.float32); w = depth > 0; c[..., :3] = (dust * .7)[..., None] * np.array([1, .92, .8]); c[..., :3] *= (1 - .55 * damp)[..., None]; c[w] = [.03, .06, .10, 1]; c[..., 3] = 1
    pv = bpy.data.images.new("pv", W, H); pv.pixels.foreach_set(c.ravel()); pv.file_format = "PNG"; pv.save(filepath=f"{ct.ROOT}/seats/DECAY/test/map_{name}.png")
    print(name, W, H, "water share", round(float(w.mean()), 3))

# where reflections are needed: hero wide camera (38.5, 0, 6.5) sees a sign at (xs, +-5, 2.75) in the floor at x = 38.5 - .70 (38.5 - xs), y = +-3.5,
# the tube bars at x 26 to 29.3, the skylight at x 25, the clock's dial at (13.5, 0)
MAIN = [(1.0, -1.7, .15), (3.4, -1.3, .9), (5.6, -1.0, 1.35), (7.6, -.7, .8), (8.8, -.5, .42), (9.6, -.35, .22), (10.6, -.1, .60), (12.0, .05, 1.05), (13.6, .05, .95), (14.7, -.1, .42), (15.7, .1, .16), (16.8, .2, .60), (18.0, .1, 1.0), (19.0, 0, 1.2),
        (20.4, -.15, .75), (21.4, -.2, .25), (22.5, -.05, .75), (23.8, .1, 1.3), (25.0, .05, 1.6), (26.2, -.1, 1.9), (27.6, 0, 1.75), (28.9, .1, 1.2), (29.4, .1, .7)]
SIDE = [[(9.2, -4.0, .25), (10.2, -3.3, .75), (11.4, -2.6, .85), (12.4, -1.5, .30), (12.2, -.6, .25)],                      # P2, in front of the record store
        [(13.4, 3.5, .35), (14.6, 2.8, .95), (16.0, 2.2, 1.05), (17.3, 1.4, .45), (18.4, .6, .30)],                          # P3, television light
        [(17.6, -4.2, .15), (18.8, -3.6, .55), (20.2, -3.3, .80), (21.4, -2.6, .55), (22.6, -1.5, .20)],                     # P4, record blade in the hero wide
        [(20.6, 4.3, .12), (21.8, 3.6, .62), (23.0, 3.1, .70), (24.4, 2.4, .85), (25.6, 1.6, .5)],                          # P5, video blade
        [(24.2, -4.4, .2), (25.4, -3.8, .5), (26.7, -3.4, .75), (28.0, -2.6, .55), (28.4, -1.4, .3)],                       # fashion blade
        [(27.3, 3.9, .25), (28.6, 3.5, .60), (29.6, 3.2, .45), (30.6, 2.9, .15)],                                           # arcade blade, rocket ride
        [(-6.2, 1.6, .2), (-5.0, 1.0, .85), (-3.8, .5, .75), (-2.6, .3, .2)], [(-3.0, -3.0, .1), (-1.6, -2.7, .55), (.2, -2.4, .35), (1.6, -2.0, .2)],
        [(2.4, 3.9, .1), (1.6, 2.8, .5), (1.4, 1.8, .4), (2.0, .6, .12)], [(-17.0, .6, .2), (-15.0, 1.0, .7), (-13.0, .8, .8), (-11.4, .5, .2)], [(5.2, -4.0, .1), (5.0, -3.2, .5), (5.0, -2.2, .3)]]
paint("ground", -21, 42, -9.5, 9.5, 4096, [], [(1.5, -.5, 7.0, 5.0, .9), (12.0, -.3, 6.0, 3.6, .9), (17.5, .2, 8.0, 3.8, .95), (25.5, 0, 5.5, 4.4, .95), (-13.5, .7, 3.2, 2.2, .6)], ct.Z0, 11, -8.0, [MAIN] + SIDE)
paint("food", 41.5, 65.5, -12, 12, 2048, [], [(47.0, -1.2, 3.0, 1.7, .75), (57.5, 5, 2.6, 1.8, .6), (60.5, -6.5, 2.4, 1.8, .6)], ct.Z1, 31, -9.5,
      [[(45.0, -1.6, .15), (46.0, -1.45, .5), (47.3, -1.2, .7), (48.6, -1.0, .45), (49.4, -.9, .1)], [(56.0, 5.8, .3), (57.4, 5.2, .9), (58.8, 4.6, .4)], [(59.4, -7.0, .3), (60.6, -6.4, .8), (61.8, -5.9, .3)]])

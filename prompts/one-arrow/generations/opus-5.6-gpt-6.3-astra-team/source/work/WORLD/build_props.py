"""WORLD: things left on the field -> publish/WORLD_PROPS.blend.  Collections WP_arrow (5), WP_spear (4), WP_hat (3), WP_shield (3), WP_grass (6), WP_straw (3), WP_rag (3), WP_fence (3).  Origin on the ground, z up.
tools/q.py cpu -- --python work/WORLD/build_props.py"""
import sys; sys.path.insert(0, "core"); from common import *
import numpy as np, frost; from world import NT, new_mat
from ground import fbm
reset(); G = np.random.default_rng(12)
def mat(name, a, b, scale=30., rough=(.5, .85), stretch=(1, 1, 1), metal=0., trans=0.):
    m, n = new_mat("WORLD_p_" + name); tc = n.vmath('MULTIPLY', n.node("ShaderNodeTexCoord").outputs["Object"], stretch); k = n.map(n.noise(tc, scale, 5, .65), .32, .68); f = n.noise(tc, scale * 7, 3); col = n.mix(k, a, b); p = n.node("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": n.map(f, .3, .7, *rough), "Metallic": metal, "Normal": n.node("ShaderNodeBump", {"Height": n.math('ADD', k, n.math('MULTIPLY', f, .5)), "Strength": .6, "Distance": .0012}).outputs[0]}); o = p.outputs[0]
    if trans: o = n.node("ShaderNodeMixShader", {0: trans, 1: o, 2: n.node("ShaderNodeBsdfTranslucent", {"Color": col}).outputs[0]}).outputs[0]
    n.node("ShaderNodeOutputMaterial", {"Surface": o}); return m
M = dict(bamboo=mat("bamboo", (.17, .10, .055), (.30, .20, .115), 40, (.35, .6), (1, 1, .12)), feather=mat("feather", (.045, .036, .03), (.36, .31, .25), 24, (.6, .9), (.3, .3, 3.), 0, .35), thread=mat("thread", (.06, .022, .018), (.12, .05, .04), 200), oak=mat("oak", (.055, .036, .024), (.13, .09, .06), 30, (.45, .8), (1, 1, .08)), lacq=mat("lacq", (.024, .022, .022), (.075, .055, .042), 14, (.28, .7)), iron=mat("iron", (.045, .042, .04), (.13, .085, .06), 30, (.35, .75), (1, 1, 1), .75), board=mat("board", (.075, .055, .04), (.17, .13, .10), 12, (.6, .9), (1, 3, .12)), grass=mat("grass", (.20, .15, .085), (.40, .32, .20), 9, (.6, .9), (1, 1, .2), 0, .3), straw=mat("straw", (.22, .165, .09), (.42, .34, .20), 60, (.55, .85)), cloth=mat("cloth", (.17, .020, .016), (.085, .012, .011), 6, (.75, .95), (1, 1, 1), 0, .25), rag=mat("rag", (.055, .05, .06), (.12, .035, .03), 5, (.8, .95), (1, 1, 1), 0, .2))
class B:
    def __init__(s): s.v = []; s.f = []; s.m = []; s.mats = []
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def tube(s, P, R, m, k=8, cap=True):
        P = np.asarray(P, float); R = np.broadcast_to(np.asarray(R, float), (len(P),)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; n0 = len(s.v); a = np.arange(k) / k * 2 * np.pi
        for p, t, r in zip(P, T, R): x = np.cross(t, (.13, .2, 1.)); x = np.cross(t, (1., .1, 0)) if np.linalg.norm(x) < .05 else x; x /= np.linalg.norm(x); y = np.cross(t, x); s.v += list(p + (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) * r)
        q = s.mi(m); L = len(P)
        for i in range(L - 1):
            for j in range(k): s.f.append((n0 + i * k + j, n0 + i * k + (j + 1) % k, n0 + (i + 1) * k + (j + 1) % k, n0 + (i + 1) * k + j)); s.m.append(q)
        if cap: s.f += [tuple(n0 + j for j in range(k))[::-1], tuple(n0 + (L - 1) * k + j for j in range(k))]; s.m += [q, q]
    def grid(s, Q, m):          # Q (n, m, 3)
        n0 = len(s.v); n, w = Q.shape[:2]; s.v += list(Q.reshape(-1, 3)); q = s.mi(m)
        for i in range(n - 1):
            for j in range(w - 1): s.f.append((n0 + i * w + j, n0 + (i + 1) * w + j, n0 + (i + 1) * w + j + 1, n0 + i * w + j + 1)); s.m.append(q)
    def out(s, cn, name, smooth=True, M4=None):
        V = np.array(s.v); V = V if M4 is None else V @ np.array(M4)[:3, :3].T + np.array(M4)[:3, 3]; me = bpy.data.meshes.new("WORLD_" + name); me.from_pydata(V.tolist(), [], s.f); [me.materials.append(M[k]) for k in s.mats]; me.polygons.foreach_set("material_index", s.m); me.update(); me.shade_smooth() if smooth else None; me.shade_auto_smooth(angle=.7) if False else None; o = bpy.data.objects.new("WORLD_" + name, me); coll(cn).objects.link(o); return o
def rot(ax, ay, az): return Euler((ax, ay, az)).to_matrix().to_4x4()
def arrow(L=.84, broken=False, stuck=.09, seed=0):       # standing on its point, nock up along +z
    g = np.random.default_rng(seed); b = B(); z = np.linspace(-stuck, L - stuck, 16); w = .004 * np.sin(z * 3 + seed); top = L * .55 if broken else 9; k = z < top; r = .0042 + .0006 * np.sin(z * 33); b.tube(np.stack([w, 0 * z, z], 1)[k], r[k], "bamboo")
    if broken: a = b.v[-8:]; b.tube([(w[k][-1], 0, z[k][-1] - .02), (.004, .004, z[k][-1] + .05)], (.0022, .0004), "bamboo", 4); return b
    e = L - stuck; b.tube([(w[-1], 0, e - .02), (w[-1], 0, e + .012)], .0052, "thread")
    for zz in (e - .045, e - .235): b.tube([(w[-3], 0, zz), (w[-3], 0, zz + .02)], .0050, "thread")
    for i in range(3):
        an = i * 2.094 + seed; u = np.array((np.cos(an), np.sin(an), 0)); zz = np.linspace(e - .215, e - .05, 12); h = .014 * np.sin(np.clip((zz - zz[0]) / .165 * 1.08, 0, 1) * np.pi * .8 + .25) ** .6 + .002 + g.normal(0, .0009, 12); h[g.integers(3, 11)] *= .45; Q = np.stack([np.stack([u * .004 + (w[-3], 0, q) for q in zz]), np.stack([u * (.004 + a) + (w[-3], 0, q + .012) + np.array((-u[1], u[0], 0)) * .002 for a, q in zip(h, zz)])]); b.grid(Q, "feather")
    return b
for i in range(5): t = [.35, .6, .18, .85, .5][i]; arrow(broken=i == 4, stuck=[.07, .12, .16, .05, .1][i], seed=i).out("WP_arrow", f"parrow{i}", True, rot(t * .8, t * .35, i))
def spear(L, r, seed, head):          # lying on the ground along x
    g = np.random.default_rng(seed); b = B(); x = np.linspace(0, L, 24); P = np.stack([x, .012 * np.sin(x * 1.3 + seed), .016 + .010 * np.sin(x * 2.2 + seed) + .02 * (seed % 2)], 1); b.tube(P, r * (1 - .12 * x / L), "oak" if seed % 2 else "lacq", 10)
    for q in range(9): a = g.uniform(0, 6.28); b.tube([P[-1] - (.04, 0, 0) + r * .6 * np.array((0, np.cos(a), np.sin(a))), P[-1] + (g.uniform(.02, .11), r * .8 * np.cos(a), r * .8 * np.sin(a))], (r * .42, .0006), "oak", 4)          # splintered end
    if head:
        b.tube([P[0] + (.06, 0, 0), P[0] - (.02, 0, 0)], r * 1.18, "iron", 10); y = np.linspace(0, 1, 9); w = .013 * np.sqrt(1 - y ** 3) + .0004; [b.grid(np.stack([np.stack([P[0][0] - .02 - y * .20, P[0][1] + s1 * w, P[0][2] + 0 * y], 1), np.stack([P[0][0] - .02 - y * .20, P[0][1] + 0 * w, P[0][2] + s2 * .0045 * (1 - y * .8)], 1)]), "iron") for s1 in (-1, 1) for s2 in (-1, 1)]
    return b
for i, (L, h) in enumerate(((2.3, 1), (1.4, 0), (3.1, 1), (.9, 0))): spear(L, .0165, i, h).out("WP_spear", f"pspear{i}")
def hat(seed):
    g = np.random.default_rng(seed); n, k = 26, 64; u = np.linspace(0, 1, n); a = np.linspace(0, 2 * np.pi, k); U, A = np.meshgrid(u, a, indexing="ij"); R = .215 * U; H = .115 * (1 - U ** 1.25); d1, d2 = g.uniform(0, 6.28, 2); dent = .035 * np.exp(-((U - .55) / .2) ** 2 - ((np.angle(np.exp(1j * (A - d1)))) / .5) ** 2); R = R * (1 + .015 * np.sin(A * 3 + d2)) - dent * .4; X = np.stack([R * np.cos(A), R * np.sin(A) * .97, H - dent + .004 * np.sin(8 * A) * U ** 4], -1); b = B(); b.grid(X, "lacq"); b.grid((X - (0, 0, .006))[:, ::-1], "straw"); return b
for i, (t, z) in enumerate((((.18, .1, 0), .01), ((3.0, .25, 1), .10), ((1.25, .2, 2), .16))): hat(i).out("WP_hat", f"phat{i}", True, Matrix.Translation((0, 0, z)) @ rot(*t))
def shield(seed):          # tate: planks, battens, leg
    g = np.random.default_rng(seed); b = B(); y0 = -.24
    for p in range(3):
        w = .16; top = 1.32 + g.normal(0, .02) - (.35 if seed == 2 and p == 2 else 0); n = 9; z = np.linspace(0, top, n); e = g.normal(0, .003, (n, 2)); f = np.stack([np.stack([.012 + 0 * z, y0 + p * w + .003 + e[:, 0], z], 1), np.stack([.012 + 0 * z, y0 + (p + 1) * w - .003 + e[:, 1], z], 1)]); k = f.copy(); k[..., 0] = -.012; b.grid(f, "board"); b.grid(k[::-1], "board"); b.grid(np.stack([f[1], k[1]]), "board"); b.grid(np.stack([k[0], f[0]]), "board"); b.grid(np.stack([np.stack([k[0][-1], k[1][-1]]), np.stack([f[0][-1], f[1][-1]])]), "board")
    for z in (.28, 1.0): b.tube([(-.024, y0, z), (-.024, y0 + .48, z + g.normal(0, .01))], .016, "board", 4)
    b.tube([(-.03, 0, 1.0), (-.52, .02, .0)], .016, "oak", 6); return b
shield(0).out("WP_shield", "pshield0", False, rot(0, -.22, 0)); shield(1).out("WP_shield", "pshield1", False, Matrix.Translation((0, 0, .06)) @ rot(.06, -1.46, .3)); shield(2).out("WP_shield", "pshield2", False, Matrix.Translation((0, 0, .02)) @ rot(.1, 1.35, 1.))
def grass(seed, n, h, sp):
    g = np.random.default_rng(seed); b = B()
    for _ in range(n):
        p = g.normal(0, sp, 2); a = g.uniform(0, 6.28); L = h * g.uniform(.35, 1.1); bend = g.uniform(.1, 1.1); u = np.linspace(0, 1, 6); w = .0021 * (1 - u) ** .7 * g.uniform(.6, 1.3) + .0002; dx, dy = np.cos(a), np.sin(a); c = np.stack([p[0] + dx * L * bend * u ** 2 * .6, p[1] + dy * L * bend * u ** 2 * .6, L * (u - .28 * bend * u ** 2.2) - .04], 1); s = np.array((-dy, dx, 0)); b.grid(np.stack([c - s * w[:, None], c + s * w[:, None]]), "grass")
        if g.random() < .25: b.tube([c[-1], c[-1] + (dx * .01, dy * .01, .035)], (.0022, .0008), "grass", 4)
    return b
for i, (n, h, sp) in enumerate(((60, .30, .035), (26, .22, .05), (90, .42, .06), (12, .18, .03), (40, .16, .08), (130, .55, .09))): grass(20 + i, n, h, sp).out("WP_grass", f"pgrass{i}")
def straw(seed, n, r):
    g = np.random.default_rng(seed); b = B()
    for _ in range(n): p = g.normal(0, r, 2); a = g.uniform(0, 6.28); L = g.uniform(.03, .16); z = g.uniform(.0, .025) * np.exp(-np.hypot(*p) / r); b.tube([(p[0], p[1], z + .003), (p[0] + np.cos(a) * L * .5, p[1] + np.sin(a) * L * .5, z + g.uniform(.0, .02)), (p[0] + np.cos(a + .2) * L, p[1] + np.sin(a + .2) * L, z + g.uniform(-.004, .02))], .0014, "straw", 4, False)
    return b
for i, (n, r) in enumerate(((160, .13), (70, .20), (300, .16))): straw(40 + i, n, r).out("WP_straw", f"pstraw{i}")
def rag(seed, w, h):
    n, k = 60, 40; X, Y = np.meshgrid(np.linspace(0, w, n), np.linspace(0, h, k), indexing="ij"); Z = .11 * np.abs(fbm(X * 5 + seed + Y * 2, Y * 6 - X * 3, seed, 3)) ** .8 + .022 * fbm(X * 15, Y * 13, seed + 5, 3) + .012; e0 = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); Z = Z * np.clip(.25 + e0 / .10, 0, 1) - .030 * (1 - np.clip(e0 / .07, 0, 1)) - .035 * np.clip(fbm(X * 3.3, Y * 3.1, seed + 41, 2) * 2, 0, 1); X2 = X + .05 * fbm(X * 5, Y * 5, seed + 9, 2); Y2 = Y + .06 * fbm(X * 4, Y * 6, seed + 12, 2); Q = np.stack([X2 - w / 2, Y2 - h / 2, Z], -1); b = B(); b.grid(Q, "rag"); ed = np.minimum(np.minimum(X / w, 1 - X / w), np.minimum(Y / h, 1 - Y / h)); bad = (fbm(X * 9, Y * 9, seed + 20, 3) * .22 + ed) < .045; bad |= fbm(X * 6, Y * 6, seed + 30, 3) > .52; f = [q for q in b.f if not any(bad.ravel()[i] for i in q)]; b.f = f; b.m = [0] * len(f); return b
for i, (w, h) in enumerate(((.62, .34), (.42, .30), (.95, .38))): rag(50 + i, w, h).out("WP_rag", f"prag{i}")
def cart():          # hand cart that broke down: one wheel off, bed on the ground, shafts in the air. Bed centre = origin
    g = np.random.default_rng(77); b = B()
    def wheel(c, ax, up, R=.56):
        c, ax, up = (np.array(q, float) for q in (c, ax, up)); ax /= np.linalg.norm(ax); up -= ax * (up @ ax); up /= np.linalg.norm(up); sd = np.cross(ax, up); a = np.linspace(0, 2 * np.pi, 29); rim = c + np.cos(a)[:, None] * up * R + np.sin(a)[:, None] * sd * R
        for r0, t in ((R, .036), (R - .055, .030)): b.tube(c + (np.cos(a)[:, None] * up + np.sin(a)[:, None] * sd) * r0, t, "oak", 6, False)
        b.tube([c - ax * .13, c - ax * .06, c + ax * .06, c + ax * .13], (.055, .085, .085, .055), "oak", 12)
        for k in range(11):
            if k in (4, 7): continue
            t = k * 2 * np.pi / 11; d = np.cos(t) * up + np.sin(t) * sd; b.tube([c + d * .06, c + d * (R - .06) * (1 if k != 2 else .55)], .021, "oak", 6)
    tl = lambda x, y, z: np.array((x, y, z + .20 + .20 * y - .11 * x))          # the bed leans on its broken side
    for y in (-.42, .42): b.tube([tl(-1.0, y, 0), tl(1.9, y * .82, .02), tl(2.5, y * .7, .05)], (.046, .040, .030), "oak", 8)
    for x in (-.9, -.35, .3, .85): b.tube([tl(x, -.50, .03), tl(x, .50, .03)], .030, "oak", 6)
    for i, y in enumerate(np.linspace(-.40, .40, 7)):
        if i == 2: continue
        x1 = .95 - (.7 if i == 5 else 0) + g.normal(0, .03); q = np.array([[tl(-1.0, y - .054, .075), tl(-1.0, y + .054, .075)], [tl(x1, y - .054, .078 + g.normal(0, .012)), tl(x1, y + .054, .078)]]); b.grid(q, "board"); lo = q.copy(); lo[..., 2] -= .022; b.grid(np.stack([q[:, 0], lo[:, 0]]), "board"); b.grid(np.stack([q[1], lo[1]]), "board"); b.grid(np.stack([q[0], lo[0]]), "board")
    for x in (-.95, .9): b.tube([tl(x, -.45, .06), tl(x, -.45, .42)], .022, "oak", 6); b.tube([tl(x, .45, .06), tl(x, .45, .36)], .022, "oak", 6)
    b.tube([tl(-1.0, .45, .36), tl(.95, .45, .34)], .020, "bamboo", 8); b.tube([tl(0, -.75, -.02), tl(0, .72, -.02)], .032, "oak", 8); wheel(tl(0, .66, -.02), (0.05, 1, .20), (0, 0, 1)); wheel((-.15, -1.05, .19), (.25, -.42, 1), (1, 0, 0)); return b
cart().out("WP_cart", "pcart")
def bundle(seed):          # straw rope bale beside the cart
    g = np.random.default_rng(seed); b = B(); n, k = 22, 26; x = np.linspace(-.38, .38, n); a = np.linspace(0, 2 * np.pi, k); R = .21 * (1 - np.abs(x / .38) ** 6 * .5)[:, None] * (1 + .05 * fbm(x[:, None] * 14, a[None] * 3, seed, 3)) - .022 * sum(np.exp(-((x - q) / .02) ** 2) for q in (-.2, 0, .2))[:, None]; b.grid(np.stack([np.repeat(x[:, None], k, 1), R * np.cos(a), R * np.sin(a) * .86 + .14], -1), "straw")
    for q in (-.2, 0, .2): b.tube(np.stack([0 * a + q, .195 * np.cos(a), .168 * np.sin(a) + .14], 1), .011, "bamboo", 6, False)
    for _ in range(150): e = g.choice((-1, 1)); p = np.array((e * .36, *(g.normal(0, .09, 2) + (0, .14)))); b.tube([p, p + (e * g.uniform(.02, .16), *g.normal(0, .05, 2))], .0016, "straw", 3, False)
    return b
for i in range(2): bundle(80 + i).out("WP_bale", f"pbale{i}")
def banner(seed, L=2.5, W=.42):          # fallen war banner: plain cloth, no crest; half under the snow, torn at the free end
    g = np.random.default_rng(seed); b = B(); n, k = 90, 26; u = np.linspace(0, L, n)[:, None]; v = np.linspace(-W / 2, W / 2, k)[None]; f = .065 * np.abs(fbm(u * 2.2 + seed + v * 1.5, v * 3 + u * .6, seed, 3)) ** .8 * 2 + .012 * fbm(u * 9, v * 12, seed + 3, 3); f = f - .055 * np.clip(fbm(u * 1.1, v * 1.4 + seed, seed + 8, 2) * 3 - .1, 0, 1); bend = .22 * np.sin(u * .9 + seed); Q = np.stack([u + 0 * v + .03 * fbm(u * 3, v * 5, seed + 4, 2), v * (1 - .16 * np.sin(u * 2.3) ** 2) + bend, f + .012], -1); keep = (fbm(u * 3.4, v * 7, seed + 6, 3) * .5 + (u / L) ** 5) < .62; b.grid(Q, "cloth"); ok = keep.ravel(); m = [i for i, q in enumerate(b.f) if all(ok[j] for j in q)]; b.f = [b.f[i] for i in m]; b.m = [b.m[i] for i in m]
    b.tube([(-.05, bend[0, 0] - W / 2 - .06, .03), (L * .5, bend[45, 0] - W / 2 - .05, .035), (L + .9, bend[-1, 0] - W / 2 - .02, .02)], (.017, .016, .012), "bamboo", 8); b.tube([(0, bend[0, 0] - W / 2 - .10, .045), (0, bend[0, 0] + W / 2 + .03, .04)], .010, "bamboo", 6); return b
for i in range(2): banner(90 + i, (2.5, 1.9)[i]).out("WP_banner", f"pbanner{i}")
def fence(seed):       # old field fence: two posts, tied rails, one rail down
    g = np.random.default_rng(seed); b = B()
    for x in (0, 1.6): l = g.normal(0, .06, 2); b.tube([(x, 0, -.3), (x + l[0] * .5, l[1] * .5, .5), (x + l[0], l[1], 1.0 + g.normal(0, .1))], (.045, .042, .036), "board", 9)
    for z in ((.38, .78) if seed != 2 else (.42,)): b.tube([(-.25, .05, z + g.normal(0, .03)), (.8, .045, z - .02), (1.9, .05, z + g.normal(0, .05))], (.026, .024, .021), "bamboo", 8)
    if seed == 2: b.tube([(-.1, .10, .02), (1.5, .35, .05)], .022, "bamboo", 8)
    return b
for i in range(3): fence(i).out("WP_fence", f"pfence{i}")
def stake(seed, L):          # a spear shaft snapped off, still standing in the mud, torn fibres on top
    g = np.random.default_rng(seed); b = B(); z = np.linspace(-.2, L, 14); w = .014 * np.sin(z * 2 + seed); r = .0165; b.tube(np.stack([w, .4 * w, z], 1), r * (1 - .06 * z), "oak" if seed % 2 else "lacq", 10); e = np.array((w[-1], .4 * w[-1], L))
    for q in range(16): a = g.uniform(0, 6.28); d = np.array((np.cos(a), np.sin(a), 0)); h = g.uniform(.02, .17) * (1 + .8 * np.cos(a - 1)); b.tube([e - (0, 0, .03) + d * r * .7, e + d * r * .8 + (0, 0, h * .6), e + d * r * g.uniform(.8, 2.4) + (0, 0, h)], (r * .34, r * .20, .0004), "oak", 4)
    if seed == 62: t = g.uniform(1.0, 1.2); b.tube([e + (0, 0, .01), e + (.16, .05, -.05), e + (.42 * t, .12, -.40 * t)], (r * .5, r * .95, r * .9), "lacq", 10)          # the other half hangs on
    return b
for i, L in enumerate((.92, .68, .46)): stake(60 + i, L).out("WP_stake", f"pstake{i}", True, rot((.22, -.35, .5)[i], (.16, .28, -.30)[i], i))
for i, (n, r) in enumerate(((620, .26), (420, .34))): straw(46 + i, n, r).out("WP_heap", f"pheap{i}")
for i, (k, turn) in enumerate((("A", (1.95, .25, .6)), ("B", (-1.25, .5, 2.2)))):          # lost helmets (our own, light version), without crest, horns and cords
    c = append_collection(f"publish/F_lite_KABUTO_{k}_n.blend", f"KABUTO_{k}"); ob = [o for o in c.all_objects if o.type == 'MESH' and not any(q in o.name for q in ("crest", "horn", "chincord"))]
    for o in ob: o.hide_viewport = False
    bpy.context.view_layer.update()
    for o in list(bpy.context.selected_objects): o.select_set(False)
    with bpy.context.temp_override(active_object=ob[0], object=ob[0], selected_objects=ob, selected_editable_objects=ob): bpy.ops.object.join()
    o = ob[0]; o.data.transform(rot(*turn) @ Matrix.Translation((0, .03, -1.68)) @ o.matrix_world); o.parent = None; o.matrix_world = Matrix(); co = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get("co", co); o.data.transform(Matrix.Translation((0, 0, -.022 - np.percentile(co[2::3], 1)))); o.name = f"WORLD_pkabuto{i}"; o.modifiers.clear(); coll("WP_kabuto").objects.link(o)
    for q in list(o.users_collection):
        if q.name != "WP_kabuto": q.objects.unlink(o)
    for q in list(c.all_objects): bpy.data.objects.remove(q)
    bpy.data.collections.remove(c)
bpy.context.view_layer.update(); tot = 0
for c in list(bpy.data.collections):
    for o in list(c.objects):
        s, f, m = {"WP_arrow": (.45, .5, .0), "WP_spear": (.75, .5, .8), "WP_hat": (.30, .55, .9), "WP_shield": (.46, .5, .9), "WP_grass": (.35, .6, 0), "WP_straw": (.45, .5, .3), "WP_rag": (.38, .35, 1.), "WP_fence": (.85, .6, .1), "WP_cart": (.80, .7, .25), "WP_bale": (.8, .5, .3), "WP_banner": (.42, .5, .35), "WP_stake": (.4, .6, .6), "WP_heap": (.35, .5, .5), "WP_kabuto": (.50, .6, 1.)}[c.name]; cs = frost.apply(None, [o], s, f, m, caps=c.name not in ("WP_grass", "WP_straw", "WP_heap", "WP_arrow", "WP_stake"), cell=.007, base=0)
        if cs:          # one mesh per prop, so it can be instanced
            bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in cs]; o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
        tot += len(o.data.polygons)
print("props faces", tot); publish("WORLD_PROPS")

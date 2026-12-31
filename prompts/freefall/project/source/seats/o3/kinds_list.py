POST = {}
# crystal
bead("oct14", .014); bead("oct20", .020); bead("oct26", .026)
fball("ball20", .020, 10, 5); fball("ball34", .034, 12, 7)
teardrop("hero_drop", .036, .062, .022, cls="crystal_hero", rich=True, bevel=.00020)
teardrop("drop_s", .021, .036, .012, cls="crystal", n=12); teardrop("drop_m", .029, .050, .017); teardrop("drop_l", .046, .084, .026, n=18, rich=True); teardrop("drop_k", .044, .066, .027, n=14)
spear("spear60", .060, .0125, .0100); spear("spear90", .090); spear("spear115", .115); spear("spear140", .140, .0205, .0165)
spear("spear200", .200, .0290, .0240, cls="crystal_near"); rosette("rosette", .046); rosette("rosette_s", .028)
spire("spire", .30, .052); spire("spire_s", .15, .030)
kind("finial", M().add(*ball(.22, 26, 13, .00035)), "crystal_finial")
bobeche("bobeche", .072); bobeche("dish", .170); fball("ball50", .050, 14, 8, "crystal_near")
# rings
PA = [(-.026, -.050), (.018, -.050), (.026, -.045), (.026, -.036), (.017, -.031), (.017, .024), (.024, .029), (.034, .040), (.034, .046), (.030, .050), (.022, .050), (.018, .0445), (-.012, .0445), (-.016, .050), (-.024, .050), (-.028, .046), (-.028, .040), (-.019, .032), (-.019, -.034), (-.026, -.040)]


def ring_ornament(q, count):
    def go(m, Rm, da):
        beading(count, .027 * q, -.0405 * q, .0062 * q)(m, Rm, da)                                             # pearls outside
        L = Rm * da; n = max(1, int(round(L / (.0195 * q)))); beading(n, -.0195 * q, -.001 * q, .0098 * q, 8, 7, (.72, .42, 2.5))(m, Rm, da)     # reeds inside
        n = max(1, int(round(L / (.0185 * q)))); beading(n, -.006 * q, -.0495 * q, .0072 * q, 10, 6, (1, 1, .8))(m, Rm, da)               # pearls underneath
        n = max(1, int(round(L / (.050 * q)))); p = L / n                                                      # Greek key on the frieze
        rects = [(x0 + p * i - L / 2, x1 + p * i - L / 2, z0 - .0035 * q, z1 - .0035 * q) for i in range(n) for x0, x1, z0, z1 in ORN.greek_key(p, .040 * q, .0052 * q)]
        ORN.boxes_on_ring(m, Rm, rects, .0024 * q, .0170 * q, onring)
        n = max(1, int(round(L / (.030 * q))))                                                                 # egg and pearl in the channel on top
        beading(n, .003 * q, .0445 * q, .0085 * q, 12, 7, (1.25, .95, .55))(m, Rm, da)
        for i in range(n): v_, f_ = sphere(.0036 * q, 8, 5); m.add(v_ + onring(Rm, -da / 2 + da * i / n, .003 * q, .0455 * q), f_, 0, True)
        a, b = lathe([(.0052, 0), (.0052, .0030), (.0040, .0042)], 6); a = a @ rotx(math.pi / 2).T * q + onring(Rm, 0, -.027 * q, .0445 * q); m.add(a, b, 0, False)     # bolt inside
    return go


for t, d in TIERS.items():
    q = dict(A=1, B=.86, C=.76, D=.64)[t]; d["q"] = q
    arc_seg("ring" + t, d["R"], d["n"], [(u * q, w * q) for u, w in PA], 8, ring_ornament(q, int(round(2 * math.pi * d["R"] / d["n"] / (.0165 * q)))))
hoop = [(.0085 * math.cos(2 * math.pi * i / 10), .0085 * math.sin(2 * math.pi * i / 10)) for i in range(10)]
def coronet(n, rt):
    """Small cut balls in brass cups standing on a hoop, pearls between them and a pearl row on its outside."""
    def go(m, Rm, da):
        for i in range(n):
            a = -da / 2 + da * (i + .5) / n; cc = onring(Rm, a, 0, rt); v, f = lathe([(.0001, -.002), (.0042, -.002), (.0030, .0012), (.0052, .0042), (.0060, .0066), (.0050, .0066), (.0001, .0046)], 12); m.add(v + cc, f, 0, True)
            v, f = ball(.0150 if i % 2 else .0125, 8, 4); m.add(v @ rotz(i * 1.1).T + cc + [0, 0, .0118 if i % 2 else .0106], f, 1)
            v, f = sphere(.0027, 8, 5); m.add(v + onring(Rm, a + da / n / 2 * .999, 0, rt + .0012), f, 0, True)
        beading(n * 3, rt * .96, 0, .0024, 8, 5)(m, Rm, da)
    return go


arc_seg("hoop2", 1.20, 48, [(u * 1.1, w * 1.1) for u, w in hoop], 8, coronet(4, .0085 * 1.1), ["brass", "crystal"])
BOWL = [("hoop2", 1.20, 1.105, 48), ("bowl1", 1.05, .880, 32), ("bowl2", .89, .700, 32), ("bowl3", .72, .555, 32), ("bowl4", .52, .425, 24)]
for n, r_, z_, k_ in BOWL[1:]: arc_seg(n, r_, k_, [(u * .75, w * .75) for u, w in hoop], 8, coronet(max(2, int(round(2 * math.pi * r_ / k_ / .036))), .0085 * .75), ["brass", "crystal"])
# arms: S curves in (radius, height), swirled in plan, with curled twigs
arm("armA", [(.05, 1.24), (.24, 1.10), (.52, 1.05), (.90, 1.20), (1.28, 1.44), (1.66, 1.50), (1.96, 1.385), (2.085, 1.33)], 4, .0165, .0100, swirl=.20, branches=((1, .95), (2, 1.45), (3, 1.0)), every=.13)
arm("armB", [(.05, 2.10), (.20, 1.99), (.42, 1.97), (.74, 2.12), (1.06, 2.32), (1.33, 2.29), (1.485, 2.18)], 4, .0140, .0090, swirl=-.16, branches=((1, .85), (2, 1.20)), every=.13)
arm("armC", [(.05, 2.92), (.16, 2.82), (.33, 2.82), (.56, 2.97), (.77, 3.08), (.938, 2.985)], 3, .0120, .0080, swirl=.12, branches=((1, .95),), every=.12)
arm("armD", [(.05, 3.76), (.13, 3.70), (.24, 3.71), (.38, 3.84), (.488, 3.79)], 3, .0100, .0072, swirl=-.05, every=.10)
arm("bracket", [(.012, -.012), (.050, -.040), (.104, -.036), (.134, .004), (.115, .046)], 1, .0085, .0065, leaf=False)
def twig(name):
    """Curled brass twig that grows inward from a ring and carries hanging crystals. Same frame as the bracket: ring at the origin, Y outward."""
    m = M(); HANG[name] = []; allp = []
    for pts, r0, r1, js in (([(0, -.018, -.004), (.030, -.085, -.050), (.022, -.175, -.040), (-.030, -.255, .006), (-.050, -.335, .022), (-.020, -.385, .004), (.012, -.360, -.012), (.004, -.335, 0)], .0085, .0040, (22, 34, 46, 54)),
                            ([(.027, -.110, -.049), (.075, -.150, -.055), (.125, -.200, -.030), (.150, -.265, -.004), (.118, -.300, -.012), (.100, -.272, -.004)], .0060, .0036, (20, 34, 48)),
                            ([(.010, -.200, -.028), (-.050, -.205, -.050), (-.115, -.215, -.036), (-.145, -.260, -.010), (-.120, -.290, -.012), (-.103, -.266, -.004)], .0056, .0034, (22, 36, 48))):
        Q, _ = crom(pts, 64); rr = np.linspace(r0, r1, 64); a, b = tube3(Q, rr, 9); m.add(a, b, 0, True); a, b = sphere(r1 * 2.1, 10, 7, Q[-1]); m.add(a, b, 0, True); allp.append(Q[::4])
        for j in js: HANG[name].append((0, Q[j] - [0, 0, rr[j]]))
        t = np.gradient(Q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.array([0, 0, 1.0]) - t * t[:, 2:]; u /= np.linalg.norm(u, axis=1)[:, None]
        for j0, ln, sg in ((3, 20, 1), (20, 18, -1), (36, 16, 1)):
            jj = np.arange(j0, j0 + ln); w = np.linspace(0, 1, ln); a, b = ORN.leaf(Q[jj] + sg * u[jj] * (rr[jj] * .95 + .011 * w ** 2.6)[:, None], sg * u[jj], r0 * 1.9, lobes=5, cup=.40, nu=26, nv=11, thick=.0010); m.add(a, b, 0, True)
    a, b = lathe([(.012, -.004), (.021, -.003), (.021, .001), (.013, .006), (.010, .008)], 20); m.add(a @ rotx(math.pi / 2).T + [0, -.018, -.004], b, 0, True)
    c = np.array([0, -.19, -.02]); m.v = [np.concatenate(m.v) - c]; kind(name, m, "brass", mass=.45); K[name]["at"] = c; ARMPTS[name] = np.concatenate(allp)


twig("twig")


def plume(name):
    """Tall curved arm of the crown: up out of the canopy, out and over like a fountain, with a curl at the end. Frame: canopy axis at the origin, Y outward, Z = height."""
    m = M(); HANG[name] = []; allp = []
    for pts, r0, r1, js in (([(0, .150, 4.300), (.010, .175, 4.385), (.030, .250, 4.480), (.045, .365, 4.540), (.030, .490, 4.530), (0, .600, 4.470), (-.015, .665, 4.395), (-.010, .655, 4.335), (0, .620, 4.330), (.002, .605, 4.360)], .0078, .0030, (26, 34, 42, 50, 58, 64, 71)),
                            ([(.034, .270, 4.492), (.100, .330, 4.500), (.175, .400, 4.480), (.225, .470, 4.425), (.205, .505, 4.385), (.175, .490, 4.395)], .0044, .0024, (24, 40, 54, 66)),
                            ([(.040, .310, 4.518), (-.030, .370, 4.520), (-.110, .430, 4.490), (-.165, .495, 4.430), (-.150, .530, 4.390), (-.120, .515, 4.400)], .0044, .0024, (24, 40, 54, 66))):
        Q, _ = crom(pts, 80); rr = np.linspace(r0, r1, 80); a, b = tube3(Q, rr, 10); m.add(a, b, 0, True); a, b = sphere(r1 * 2.2, 12, 8, Q[-1]); m.add(a, b, 0, True); allp.append(Q[::4])
        for j in js: HANG[name].append((0, Q[j] - [0, 0, rr[j]]))
        t = np.gradient(Q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.array([0, 0, 1.0]) - t * t[:, 2:]; u /= np.maximum(np.linalg.norm(u, axis=1), 1e-6)[:, None]
        for j0, ln, sg in (((3, 24, 1), (6, 15, -1)) if r0 > .006 else ()):
            jj = np.arange(j0, min(j0 + ln, 80)); w = np.linspace(0, 1, len(jj)); a, b = ORN.leaf(Q[jj] + sg * u[jj] * (rr[jj] * .95 + .020 * w ** 2.6)[:, None], sg * u[jj], r0 * 2.2, lobes=6, cup=.40, nu=34, nv=13, thick=.0011); m.add(a, b, 0, True)
        ds = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; x = ds[13 if r0 > .006 else 7]; i = 0          # cut balls threaded on the stem, touching like a rope of pearls
        while x < ds[-1] - .014:
            L_ = (.026, .017, .021, .017)[i % 4] * (1.0 if r0 > .006 else .86); x += L_ / 2; j = int(np.searchsorted(ds, x)); a, b = ball(L_, 8, 4); m.add(a @ rotz(i * 1.3).T + Q[min(j, 79)], b, 1); x += L_ / 2 + .0012; i += 1
    c = np.array([0, .36, 4.44]); m.v = [np.concatenate(m.v) - c]; kind(name, m, "brass", ["brass", "crystal"], mass=.9); K[name]["at"] = c; K[name]["tips"] = [np.array(t) for t in ((0, .660, 4.345), (.190, .500, 4.402), (-.135, .522, 4.402))]; ARMPTS[name] = np.concatenate(allp)


plume("plume")
# two-piece ribs of the bowl, from its top hoop to the collar
arm("rib", [(r_, z_) for _n, r_, z_, _k in BOWL], 2, .0050, .0045, swirl=.16, leaf=False)
kind("pin", M().add(*lathe([(.0028, -.5), (.0028, .5)], 8)), "brass", mass=.05)
# stem
sp = [(.030, .25), (.060, .262), (.060, .275), (.034, .30), (.026, .36), (.026, .56), (.040, .585), (.058, .625), (.040, .665), (.028, .69), (.028, 1.02), (.046, 1.05), (.046, 1.07), (.036, 1.09), (.066, 1.15),
      (.078, 1.21), (.078, 1.27), (.060, 1.31), (.036, 1.34), (.045, 1.36), (.045, 1.38), (.030, 1.41), (.028, 1.60), (.042, 1.63), (.064, 1.69), (.042, 1.76), (.028, 1.79), (.028, 1.96), (.044, 1.99), (.036, 2.01),
      (.062, 2.06), (.070, 2.12), (.056, 2.17), (.034, 2.20), (.042, 2.23), (.028, 2.26), (.026, 2.45), (.040, 2.48), (.060, 2.54), (.038, 2.61), (.026, 2.64), (.026, 2.79), (.040, 2.82), (.034, 2.84), (.056, 2.89),
      (.062, 2.94), (.050, 2.99), (.032, 3.02), (.038, 3.05), (.026, 3.08), (.024, 3.28), (.036, 3.31), (.055, 3.37), (.036, 3.44), (.024, 3.47), (.024, 3.62), (.038, 3.65), (.032, 3.67), (.048, 3.72), (.054, 3.77),
      (.044, 3.82), (.030, 3.85), (.036, 3.88), (.026, 3.91), (.026, 4.08), (.042, 4.11), (.060, 4.16), (.045, 4.21), (.034, 4.24), (.034, 4.36), (.050, 4.38), (.044, 4.42), (.026, 4.45), (.026, 4.50)]
# the shafts between the knobs: a slim brass core inside cut glass drums with pearled brass collars (Osler, Baccarat)
GLASS, sp2 = [], []
for i, (r, z) in enumerate(sp):
    sp2.append((r, z))
    if i + 1 < len(sp) and r < .0345 and abs(sp[i + 1][0] - r) < .0025 and sp[i + 1][1] - z > .115:
        z1 = sp[i + 1][1]; a, b = z + .012, z1 - .012; sp2 += [(r, z + .008), (.0125, z + .010), (.0125, z1 - .010), (r, z1 - .008)]; n_ = max(1, int(round((b - a) / .066))); GLASS += [(a + (b - a) * (j + .5) / n_, (b - a) / n_, r * 1.42 + .004 * (j % 2 == 0)) for j in range(n_)]
sp = sp2
stem(sp, [.25, .50, .75, 1.04, 1.36, 1.60, 1.98, 2.20, 2.47, 2.81, 3.02, 3.30, 3.64, 3.85, 4.10, 4.24, 4.50], glass=GLASS)
lathed("canopy", [(.030, 4.262), (.160, 4.256), (.186, 4.268), (.190, 4.282), (.180, 4.296), (.120, 4.312), (.075, 4.345), (.055, 4.375), (.030, 4.38)], "brass", 48, mass=2.2)
lathed("collar", [(.030, .262), (.098, .250), (.122, .256), (.128, .270), (.121, .284), (.090, .292), (.060, .310), (.030, .315)], "brass", 48, mass=1.1)
lathed("finial_cap", [(.074, .188), (.080, .194), (.078, .202), (.060, .214), (.036, .226), (.028, .236), (.036, .246), (.030, .256)], "brass", 40, mass=.5)
# lamp: heights above the bracket's end
lathed("lampcup", [(.006, 0), (.012, .002), (.021, .012), (.026, .019), (.026, .022), (.012, .0225)], "brass", 24, mass=.06)
lathed("socket", [(.0125, .026), (.0150, .028), (.0150, .032), (.0128, .035), (.0135, .048), (.0155, .054), (.0135, .056)], "brass", 24, mass=.03)
lathed("sleeve", [(.0113, .050), (.0112, .120), (.0114, .134), (.0106, .1405), (.0085, .1410)], "sleeve", 24, mass=.03)
lathed("bulbcap", [(.0082, .138), (.0084, .148), (.0095, .152), (.0085, .154)], "brass", 20, mass=.006)
flame = [(.0070, .151), (.0088, .156), (.0132, .167), (.0160, .180), (.0166, .190), (.0150, .203), (.0112, .218), (.0070, .231), (.0034, .242), (.0012, .2485), (0, .2500)]
lathed("bulb", flame, "lamp_glass", 24, mass=.012)
def fil(m, c):
    pass
# plain carbon hairpin of an 1880 lamp (a spiral read as the digit 3 from some sides)
_t = np.linspace(0, 1, 60); _u = math.pi * np.clip((_t - .36) / .28, 0, 1); _p = np.stack([-.0040 * np.cos(_u) * (.72 + .28 * np.clip(np.minimum(_t, 1 - _t) / .36, 0, 1)), 0 * _t, np.where(_t < .36, -.016 + .0275 * _t / .36, np.where(_t > .64, -.016 + .0275 * (1 - _t) / .36, .0115 + .0045 * np.sin(_u)))], 1)


def helix():
    T = np.gradient(_p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S = []
    for p, t in zip(_p, T):
        a = np.array([0, 1.0, 0]); b = np.cross(a, t)
        S.append([p + .00055 * (math.cos(2 * math.pi * j / 5) * a + math.sin(2 * math.pi * j / 5) * b) for j in range(5)])
    v, f = loft(S)
    return (v, f) if volume(v, f) > 0 else (v, [tuple(reversed(q)) for q in f])
kind("filament", M().add(*helix(), 0, True), "lamp_glow", mass=.001)


# ---- shackle and thimble (chandelier frame heights, origin set to the middle) ----
def rope_tube(X, rad, lay=.16, k=36, hand=1):
    """Sweep a six-lobed rope section along X (n, 3) with parallel transport; good enough where the lens does not stop."""
    T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    u = np.cross(T[0], [.3, .9, .2]); u /= np.linalg.norm(u); S = []
    for p, t, q in zip(X, T, s):
        u = u - t * (u @ t); u /= np.linalg.norm(u); w = np.cross(t, u); a = 2 * np.pi * np.arange(k) / k; tw = hand * 2 * np.pi * q / lay
        d = (a - tw) % (np.pi / 3) - np.pi / 6; r = rad * (.65 * np.cos(d) + np.sqrt(np.maximum(.35 ** 2 - (.65 * np.sin(d)) ** 2, 0)))
        S.append(p + r[:, None] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    v, f = loft(S)
    return (v, f) if volume(v, f) > 0 else (v, [tuple(reversed(q)) for q in f])


def shackle_kinds():
    yaw = rotz(R(32)); xr = roty(math.pi / 2)
    m = M(); a, b = lathe([(.026, 4.495), (.026, 4.503), (.018, 4.508), (.015, 4.514), (.013, 4.520)], 24); m.add(a, b, 0, True)
    a, b = torus(.0165, .0065, 28, 12, axis="x"); m.add(a @ yaw.T + [0, 0, 4.532], b, 0, True)
    kind("stem_eye", m, "brass", recentre=True, mass=.4); K["stem_eye"]["zc"] = (4.495 + 4.555) / 2
    z = [(-.031, 4.532), (-.034, 4.56), (-.040, 4.60), (-.040, 4.645), (-.027, 4.680), (0, 4.6935), (.027, 4.680), (.040, 4.645), (.040, 4.60), (.034, 4.56), (.031, 4.532)]
    P, _ = crom(z, 60); X = np.stack([P[:, 0], np.zeros(60), P[:, 1]], 1); m = M(); S = []
    T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    for p, t in zip(X, T):
        n = np.cross(t, [0, 1.0, 0]); r = .0105 + .0022 * max(0, 1 - abs(p[0]) / .03)
        S.append([p + r * (math.cos(2 * math.pi * j / 18) * n + math.sin(2 * math.pi * j / 18) * np.array([0, 1.0, 0])) for j in range(18)])
    v, f = loft(S); f = f if volume(v, f) > 0 else [tuple(reversed(q)) for q in f]; m.add(v, f, 0, True)
    for sg in (-1, 1):                                           # the two ears
        a, b = lathe([(.010, -.0085), (.0195, -.0085), (.0205, -.006), (.0205, .006), (.0195, .0085), (.010, .0085)], 28); m.add(a @ xr.T + [sg * .031, 0, 4.532], b, 0, True)
    a, b = lathe([(.0095, -.052), (.0095, .046)], 24); m.add(a @ xr.T + [0, 0, 4.532], b, 0, True)
    a, b = lathe([(.0165, .046), (.0165, .0575), (.0140, .0595)], 6); m.add(a @ xr.T + [0, 0, 4.532], b, 0, False)                      # bolt head
    a, b = lathe([(.0165, -.055), (.0165, -.0425)], 6); m.add(a @ xr.T + [0, 0, 4.532], b, 0, False)                                    # nut
    a, b = lathe([(.0016, -.022), (.0016, .017)], 8); m.add(a + [-.0585 + .010, 0, 4.532], b, 0, True)                                  # split pin
    m.v = [np.concatenate(m.v) @ yaw.T]; kind("shackle", m, "steel", recentre=True, mass=2.4); v = np.concatenate([[4.5105], [4.7062]]); K["shackle"]["zc"] = None
    m = M(); zb = 4.6935 + .0127; y2 = rotz(R(32 + 90))          # the eye of the cable hangs over the bow, at right angles to it
    lo = 4.6785 - .0035
    loop = [(.0035, 4.752), (.012, 4.735), (.0235, 4.708), (.0225, 4.684), (.0, 4.6675), (-.0225, 4.684), (-.0235, 4.708), (-.012, 4.735), (-.0035, 4.752)]
    P, _ = crom(loop, 90); X = np.stack([P[:, 0], np.zeros(90), P[:, 1]], 1); m.add(*rope_tube(X * [1.22, 1, 1] + [0, 0, -.004], .0085, .075), 0, True)
    lin_, _ = crom([(a * .72, z + .0045 * (1 if z < 4.70 else 0)) for a, z in loop], 70); Y = np.stack([lin_[:, 0], np.zeros(70), lin_[:, 1]], 1)
    a, b = tube_path(Y[:, [1, 0, 2]], .0045, 8, flat=2.1); m.add(a[:, [1, 0, 2]], [tuple(reversed(q)) for q in b], 0, True)
    fer = [(.0100, 4.741), (.0158, 4.743), (.0170, 4.747), (.0170, 4.754), (.0156, 4.7555), (.0156, 4.758), (.0170, 4.7595), (.0170, 4.766), (.0156, 4.7675), (.0156, 4.770), (.0170, 4.7715), (.0170, 4.779), (.0155, 4.783), (.0125, 4.7845), (.0100, 4.7845)]
    a, b = lathe(fer, 32); m.add(a * [1.12, .92, 1], b, 0, True)
    m.v = [np.concatenate(m.v) @ y2.T]; kind("thimble", m, "steel", recentre=True, mass=.7)


def recz(name, build):
    pass


_keep = {}
_k0 = kind
def kind_zc(name, m, *a, **k):                                    # remember where the middle was before recentring
    v = m.verts(); c = (v.max(0) + v.min(0)) / 2; r = _k0(name, m, *a, **k); r["zc"] = float(c[2]); r["off"] = c; return r
kind = kind_zc
shackle_kinds(); kind = _k0


def boss(name, D):
    """Cut crystal knob that points down out of a brass leaf cup; sits under rings and arm joints."""
    r = D / 2; p = []
    for la, n, ph in ((-8, 12, 0), (-32, 12, .5), (-56, 8, 0)):
        for j in range(n):
            a = 2 * math.pi * (j + ph) / n; d = r * (1 if la > -20 else .985 if la > -40 else .97)
            p.append(((math.cos(a) * math.cos(R(la)), math.sin(a) * math.cos(R(la)), math.sin(R(la))), d))
    p += [((0, 0, -1), r * .93), ((0, 0, 1), r * .10)]
    m = M().add(*cut(p, D)); n = 48; S = []
    for rr, z, w in ((.30, .62, 0), (.52, .50, 0), (.80, .32, .04), (1.02, .10, .10), (1.10, -.06, .22), (1.06, -.075, .22), (.98, .09, .08), (.76, .28, .03), (.5, .42, 0), (.28, .5, 0)):
        S.append([(r * rr * (1 - w * (.5 - .5 * math.cos(12 * 2 * math.pi * i / n))) * math.cos(2 * math.pi * i / n), r * rr * (1 - w * (.5 - .5 * math.cos(12 * 2 * math.pi * i / n))) * math.sin(2 * math.pi * i / n), r * (z + w * .8 * (.5 - .5 * math.cos(12 * 2 * math.pi * i / n)))) for i in range(n)])
    v, f = loft(S, closed_ends=True); f = f if volume(v, f) > 0 else [tuple(reversed(q)) for q in f]
    m.add(v, f, 1, True); kind(name, m, "crystal_near", ["crystal_near", "brass"], top=r * .62, bot=-r * .93)


boss("boss", .064)


# ---------------------------------------------------------------- cast ornament (meshes only; masses and rows stay)
def dress(name, fn):
    k = K[name]; fn(k["m"], k.get("zc", 0.0) or 0.0); k["half"] = np.abs(k["m"].verts()).max(0).tolist()


def stem_leaves(prof, n, W, phase=0.0, **kw):
    i = next(i for i, (a, b) in enumerate(CUTS) if a <= prof[0][1] < b); dress(STEM[i][0], lambda m, _: ORN.leaves_round(m, prof, n, W, phase, STEM[i][1], **kw))


for z, r in ((1.21, .078), (2.12, .070), (2.94, .062), (3.77, .054)):            # calyx under every hub, the arms grow out of it
    h = .115 * r / .078
    stem_leaves([(r * .62, z - h), (r * .95, z - h * .55), (r * 1.10, z - h * .12), (r * 1.34, z + h * .10), (r * 1.52, z + h * .02)], 8, r * .42, math.pi / 8)
    stem_leaves([(r * .60, z - h * .98), (r * .92, z - h * .60), (r * 1.02, z - h * .30), (r * 1.16, z - h * .22)], 8, r * .30, 0)
for z, r in ((.625, .058), (1.69, .064), (2.54, .060), (3.37, .055), (4.16, .060)):   # knobs held by leaves
    h = .072 * r / .06
    stem_leaves([(r * .60, z - h * .95), (r * .90, z - h * .50), (r * 1.08, z - h * .05), (r * 1.20, z + h * .22), (r * 1.38, z + h * .24)], 8, r * .36, 0)
sph = lambda th, k=1.0: (.1125 * k * math.sin(R(th)), .11 + .1125 * k * math.cos(R(th)))
dress("finial_cap", lambda m, zc: (ORN.leaves_round(m, [sph(24, 1.05), sph(36, 1.02), sph(50, 1.015), sph(63, 1.03), sph(70, 1.12)], 8, .034, 0, zc, lobes=6, nu=44, nv=21, cup=.16),
                                   ORN.leaves_round(m, [sph(22, 1.10), sph(32, 1.07), sph(42, 1.06), sph(50, 1.10)], 8, .022, math.pi / 8, zc, nu=30, nv=15, cup=.18)))


def pearls(m, r, z, n, s, sq=(1, 1, 1)):
    for i in range(n):
        a = 2 * math.pi * i / n; v, f = sphere(s, 10, 7, (r * math.cos(a), r * math.sin(a), z), sq); m.add(v, f, 0, True)


dress("collar", lambda m, zc: (ORN.leaves_round(m, [(.040, .3135 + .002), (.070, .303), (.098, .2935), (.119, .2940), (.134, .284)], 12, .0155, 0, zc, cup=.10), pearls(m, .1285, .270 - zc, 60, .0050), pearls(m, .036, .318 - zc, 24, .0036)))
dress("canopy", lambda m, zc: (ORN.leaves_round(m, [(.064, 4.365), (.100, 4.328), (.140, 4.313), (.176, 4.305), (.202, 4.290)], 16, .0185, 0, zc, cup=.10), pearls(m, .191, 4.280 - zc, 80, .0056), pearls(m, .060, 4.376 - zc, 30, .0048)))
dress("lampcup", lambda m, zc: ORN.leaves_round(m, [(.0075, .0005), (.0165, .0055), (.0240, .0135), (.0300, .0195), (.0335, .0185)], 6, .0092, 0, zc, lobes=3, nu=14, nv=9, thick=.0008))
_b = np.array([(.012, -.012), (.050, -.040), (.104, -.036), (.134, .004), (.115, .046)]); _B, _ = crom(_b, 40); _c = ARMS["bracket"][0]
def bracket_leaf(m, _):
    for i0, i1, sg in ((3, 24, 1), (14, 34, -1)):
        P = _B[i0:i1]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([-T[:, 1], T[:, 0]], 1) * sg; w = np.linspace(0, 1, len(P)); Q = P + n * (.0082 + .010 * w ** 3)[:, None] - _c[1][1:]
        z0 = np.zeros(len(P)); a, b = ORN.leaf(np.stack([z0, Q[:, 0], Q[:, 1]], 1), np.stack([z0, n[:, 0], n[:, 1]], 1), .0125, lobes=4, cup=.5, nu=18, nv=11, thick=.0009); m.add(a, b, 0, True)
dress("bracket_0", bracket_leaf)

"""what burns: wood pieces as capsules (a, b, radius, strength) in the item's own frame (metres, z up, wind = +y). Shared by the sim and by core/fire.py (wood meshes)."""
import random, math
def logs(seed, n=9, r0=.55, h=.55, rad=.05, st=1.):
    rnd = random.Random(seed); caps = []
    for i in range(n):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, r0); x, y = r * math.cos(a), r * math.sin(a) * 1.3; b = rnd.uniform(0, 3.14); l = rnd.uniform(.25, .6); z = rnd.uniform(.05, h)
        caps.append(((x - l * math.cos(b), y - l * math.sin(b), z), (x + l * math.cos(b), y + l * math.sin(b), z + rnd.uniform(-.1, .35)), rad, st))
    return caps
def cart():
    c = []
    for y in (-.45, 0, .45): c.append(((-1.0, y, .78 + .06 * y), (.95, y, .62 + .05 * y), .05, 1))
    for x in (-.8, -.2, .4): c.append(((x, -.5, .8 - x * .08), (x, .52, .82 - x * .08), .045, .9))
    c += [((-.9, -.48, .85), (-.95, -.5, 1.35), .035, .9), ((.2, -.5, .75), (.15, -.52, 1.2), .035, .8), ((-.9, -.5, 1.3), (.2, -.5, 1.2), .035, 1), ((-.9, .5, .85), (-1., .55, 1.3), .035, 1)]
    for k in range(7):          # near wheel, lying half broken
        a0, a1 = math.tau * k / 9, math.tau * (k + 1) / 9; c.append(((-.1 + .55 * math.cos(a0), .62 + .1 * math.sin(a0), .55 + .55 * math.sin(a0)), (-.1 + .55 * math.cos(a1), .62 + .1 * math.sin(a1), .55 + .55 * math.sin(a1)), .035, .8))
    return c
def heap():
    """overturned cart with its load of hay, burning low and broad: 4.6 m along x (across the picture), 1.1 m high, two uneven peaks"""
    rnd = random.Random(23); c = []
    top = lambda x: .30 + .62 * math.exp(-((x + .95) / .75) ** 2) + .42 * math.exp(-((x - 1.05) / .6) ** 2)
    for i in range(46):         # bundles of hay on the mound
        x = rnd.uniform(-2.2, 2.1); y = rnd.gauss(0, .36); z = max(.06, top(x) * (1 - (y / 1.0) ** 2) * rnd.uniform(.55, 1.)); a = rnd.uniform(-.7, .7) + (0 if rnd.random() < .6 else 1.4); l = rnd.uniform(.14, .34)
        hot = .55 + .45 * math.sin(2.1 * x + .8) ** 2; c.append(((x - l * math.cos(a), y - l * math.sin(a), z), (x + l * math.cos(a), y + l * math.sin(a), max(.05, z + rnd.uniform(-.14, .14))), rnd.uniform(.05, .10), hot * rnd.uniform(.75, 1.)))
    for x, z in ((-1.5, .95), (-.9, 1.12), (-.3, .9)): c.append(((x, -.62, z - .25), (x + .12, .55, z + .12), .04, .9))        # ribs of the bed
    c += [((-1.9, -.5, .72), (.35, -.55, .98), .05, 1.), ((-1.8, .5, .9), (.3, .5, 1.02), .045, .9), ((.2, -.4, .75), (2.25, -.75, .12), .045, .8), ((.1, .3, .7), (2.0, .7, .10), .04, .7)]     # sides and shafts
    for k in range(8):          # wheel leaning on the heap
        a0, a1 = math.tau * k / 10, math.tau * (k + 1) / 10; q = lambda t: (.55 + .5 * math.cos(t), -.78 + .16 * math.sin(t), .52 + .5 * math.sin(t)); c.append((q(a0), q(a1), .035, .75))
    return c
def stakes():
    rnd = random.Random(12); c = []
    for i in range(7): y = -1.05 + .35 * i + rnd.uniform(-.08, .08); x = rnd.uniform(-.15, .15); h = rnd.uniform(.7, 1.6); c.append(((x, y, .05), (x + rnd.uniform(-.5, -.15), y + rnd.uniform(-.2, .25), h), .045, 1))
    return c + [((-.25, -1.1, .55), (-.2, .9, .7), .035, .9), ((.3, -.6, .06), (.1, .7, .12), .05, 1)]
def torch(): return [((.01, 0, .0), (0, .01, .16), .036, 1), ((-.03, -.02, .02), (-.02, .03, .1), .022, 1), ((.03, .03, .0), (.035, -.03, .07), .02, 1)]
def _fort():
    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "core")); import fort, ground; return fort, ground
G0 = (145., 5., 10.)          # world point of the GREAT set's origin
def great():
    """flames only where WORLD's table says the roof is burnt open: along ridges, eaves, windows. (core/fort.py, metres relative to G0)"""
    fort, ground = _fort(); rnd = random.Random(8); c = []
    for b in fort.FORT:
        n, k, x, y, turn, w, d, wh, st, ruin = b
        if k == "thatch" or not 126 < x < 162: continue
        z0 = float(ground.ground_z(x, y)); H = fort.top(b); a = math.radians(turn); px = lambda u, v, z: (x + v * math.cos(a) - u * math.sin(a) * 0 - G0[0], y + u * math.cos(a) - G0[1], z0 + z - G0[2])
        m = max(1, int(round(w / 4.2 * (.4 + ruin)))); hw = w * .36
        for i in range(m):          # pieces of burning ridge / rafters, uneven, with gaps
            u = -hw + 2 * hw * (i + rnd.uniform(.2, .8)) / m; l = rnd.uniform(.5, 1.3) * min(1., w / 8); z = H * rnd.uniform(.72, .93); c.append((px(u - l, rnd.uniform(-.8, .8), z + rnd.uniform(-.8, .4)), px(u + l, rnd.uniform(-.8, .8), z + rnd.uniform(-.8, .6)), rnd.uniform(.55, 1.0) * (.75 + .5 * ruin), 1.))
        for i in range(int(round(1 + 2.4 * ruin * st ** .5))):          # out of windows and doors on our side
            u = rnd.uniform(-hw, hw); z = wh * rnd.uniform(.35, .7) + rnd.randrange(st) * wh * .8; z = min(z, H * .7); c.append((px(u - .35, -d * .5 - .1, z), px(u + .35, -d * .5 - .3, z + .5), .34, 1.))
    for (x, y) in ((133.5, 11.5), (131.8, -11), (149, 40)): z = float(ground.ground_z(x, y)); c.append(((x - G0[0], y - 1.2 - G0[1], z + .5 - G0[2]), (x - G0[0], y + 1.2 - G0[1], z + 1.2 - G0[2]), .8, .9))
    return c
def house(seed=5):
    """thatched house, roof burning: ridge along y"""
    rnd = random.Random(seed); c = []
    for i in range(5): y = -2.6 + 1.3 * i + rnd.uniform(-.4, .4); z = rnd.uniform(2.6, 4.6); c.append(((rnd.uniform(-1.2, .3), y - .5, z), (rnd.uniform(-.8, .6), y + .5, z + rnd.uniform(-.7, .5)), rnd.uniform(.24, .4), 1.))
    return c + [((-2.6, -.9, .9), (-2.7, -.6, 1.5), .16, 1), ((-2.4, 1.7, .4), (-2.5, 2.4, .5), .18, .9)]
W = dict(g=33, wind=(-.1, .5, 0), cover=-.13, noise=.11, conf=.4, zst=.2, cool=1.3, jet=.9, hz=210, ex=0.)
G0_ = G0
SETS = {  # size m, corner, sim values, look values
    "LOGS":   dict(view=((-1.3,-1.4,0),(1.3,2.3,5.3)), slices=(0,0), fade=(.12, .36), half=.8, size=(3.2, 4.0, 5.6), org=(-1.6, -1.45, 0), dx=.0125, caps=logs(4), sim=W, st=dict(life=.62, smk=(.8, 2.2), thin=.9, ks=.012), spin=1.5),
    "LOGS2":  dict(view=((-1.4,-1.4,0),(1.4,2.3,5.3)), slices=(0,0), fade=(.12, .36), half=.8, size=(3.2, 4.0, 5.6), org=(-1.6, -1.45, 0), dx=.0125, caps=logs(9, 11, .75, .4), sim={**W, "seed": 5}, st=dict(life=.6, smk=(.8, 2.2), thin=.9, ks=.014), spin=1.5),
    "HEAP":   dict(view=((-2.95,-1.5,0),(2.95,2.3,4.1)), slices=(0,0), fade=(.22, .62), half=.8, size=(6.4, 4.2, 4.2), org=(-3.2, -1.65, 0), dx=.0175, caps=heap(), sim={**W, "seed": 17, "g": 27, "cover": -.10, "noise": .22, "jet": .7}, st=dict(life=.44, smk=(.6, 1.9), thin=.9, ks=.018), spin=1.5),
    "CART":   dict(view=((-1.6,-1.4,0),(1.6,2.3,5.3)), slices=(0,0), fade=(.12, .36), half=.8, size=(4.0, 4.0, 5.6), org=(-2.0, -1.45, 0), dx=.0125, caps=cart(), sim={**W, "seed": 7}, st=dict(life=.6, smk=(.7, 2.), thin=.9, ks=.016), spin=1.5),
    "STAKES": dict(view=((-1.2,-1.7,0),(.9,2.4,4.5)), slices=(0,0), fade=(.12, .36), half=.6, size=(2.8, 4.4, 4.8), org=(-1.6, -1.75, 0), dx=.0125, caps=stakes(), sim={**W, "seed": 11, "cover": -.18}, st=dict(life=.5, smk=(.7, 1.8), thin=.9, ks=.012), spin=1.4),
    "TORCH":  dict(view=((-.27,-.3,-.08),(.27,.6,1.15)), size=(.64, .96, 1.28), org=(-.32, -.34, -.1), dx=.005, caps=torch(), sim=dict(g=28, wind=(-.05, .3, 0), cover=.0, noise=.03, conf=.2, zst=.2, cool=1.8, jet=.3, hz=300, mix=.03), st=dict(life=.30, smk=(.5, 1.2), ks=.006), spin=.9),
    "HOUSE":  dict(view=((-5, -6, 0), (5, 22, 29)), slices=(0, 0), half=2.5, fade=(.16, .34), size=(11, 29, 30), org=(-5.5, -6.5, 0), dx=.078, caps=house(), sim=dict(g=34, wind=(-.3, 2.5, 0), cover=-.10, noise=.45, conf=.9, zst=.14, cool=.7, jet=2.6, hz=125, mix=.01), st=dict(life=.95, smk=(.85, 1.9), ks=.055, thin=2.0), spin=4.6),
    "HOUSE_S":  dict(view=((-5, -6, 0), (5, 25, 24)), slices=(0, 0), half=2.5, fade=(.18, .40), size=(11, 32, 25), org=(-5.5, -6.5, 0), dx=.078, caps=house(9)[1:5:2] + house(9)[5:], sim=dict(g=26, wind=(-.3, 2.9, 0), cover=-.13, noise=.5, conf=1.1, zst=.17, cool=.8, jet=1.6, hz=125, mix=.012, seed=4), st=dict(life=.75, smk=(.30, 1.0), ks=.16, thin=3.5), spin=5.),
    "GREAT":  dict(view=((-17, -34, -8), (17, 72, 78)), mid=(-3, 0, 0), slices=(0, 0), half=8, look=dict(kf=.3), size=(36, 109, 88), org=(-18, -36, -8.5), dx=.175, caps=great(), sim=dict(g=34, wind=(-.6, 2.6, 0), cover=-.12, noise=1.4, conf=1.1, zst=.13, cool=.42, jet=4.5, hz=78, mix=.008), st=dict(life=1.35, smk=(.8, 2.0), ks=.17), spin=9.)}

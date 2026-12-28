"""world hall: frames 1-150 + plates -29..0.   blender -b --python build_dev.py -- [out.blend | nosave]"""
import sys, os, time, math
if sys.platform == "win32": import ctypes; _k = ctypes.windll.kernel32; _k.SetPriorityClass(_k.GetCurrentProcess(), 0x4000)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); T0 = time.time()
import bpy; from hall_kit import *; import hall_water as HW_, hall_fx as fx, hall_flood as fl, standins as si, look
from mathutils import Quaternion, Euler
from hall_water import tau
say = lambda *a: print("BUILT", *a, "%.0fs" % (time.time()-T0), flush=True)
OUTF = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--")+1 else HERE+"/hall_dev.blend"
PUB = os.environ.get("PUB") == "1"; SIM = "m"; CA = HERE+("/cache/"+SIM if PUB else "/sim/out_"+SIM); CF = HERE+"/sim/out_fall"; CR = "//cache/"+SIM if PUB else CA                              # simulation folders (published file: //cache)
bpy.context.preferences.filepaths.save_version = 0; wipe(); s = bpy.context.scene; (bpy.ops.wm.save_as_mainfile(filepath=OUTF, compress=True) if PUB else None); H = build_hall(); cam = camera(); say("hall"); X = 151; WC = Vector(WAVE_C)
wc = col(P+"water"); a, b, a2 = HW_.add_wave(wc, last=44, spray=520_000); sk, sx, sD = HW_.add_skirt(wc, 43); body = bpy.data.collections.new(P+"body"); body.objects.link(a); body.objects.link(sk); say("wave", len(a.data.vertices), len(b.data.vertices))
if os.path.exists(CA+"/w_150.vdb"): fl.add_surface(P+"flood", wc, CR, "w_", [(34, 150)], cut=(lambda f: float(np.interp(f, (34, 38, 42, 45, 46, 47), (.55, .55, .7, .8, 1.0, 40.))), 33, 49)); body.objects.link(bpy.data.objects[P+"flood"]); fl.add_drops(P+"flooddrops", wc, CR, "p_", [(34, 150)], free=(bpy.data.objects[P+"bench_e11"], 47, 52))
if os.environ.get("FALL") and os.path.exists(CF+"/u_72.vdb"): fl.add_surface(P+"fall", wc, CF, "u_", [(-22, 37)], 30); fl.add_drops(P+"falldrops", wc, CF, "q_", [(-22, 37)], 30)
fx.add_crown(wc)
import numpy as np
def over_rim(n, seed):
    """places on the falls: wall x, world x / depth / height of the rim"""
    r = np.random.default_rng(seed); w = np.array([q[1] for q in HW_.FALLS]); k = r.choice(len(w), n, p=w/w.sum()); x = np.array([q[0] for q in HW_.FALLS])[k]+r.uniform(-.5, .5, n)*w[k]; x = np.where(np.random.default_rng(seed+90).random(n) < .30, np.random.default_rng(seed+91).uniform(-6.9, 6.9, n), x); x = x+.05*np.sin(x*31.);      # some of it everywhere: no rectangular gaps
    D = np.interp(x, sx, sD); s_ = 1+HW_.FL*D; return x, (x-HW_.R0[0])*s_+HW_.R0[0], D, (WB+.04-HW_.R0[1])*s_+HW_.R0[1], r
n = 800_000; x_, X_, D_, Z_, r_ = over_rim(n, 21); XS = np.sort(X_[r_.integers(0, n, 420)]); X_ = np.where(r_.random(n) < .75, XS[np.searchsorted(XS, X_).clip(0, 419)]+r_.normal(0, .010, n), X_); fb = r_.uniform(-15, 26, n); tt = np.array([tau(f) for f in range(0, 31)]); fx.ballistic(P+"pour", wc, np.stack([X_, -D_-.04-np.interp(fb, np.arange(31), tt)-np.abs(r_.normal(0, .07, n)), Z_+r_.normal(0, .03, n)], 1), np.stack([r_.normal(0, .10, n), -(.35+1.1*r_.random(n)**1.4), r_.normal(-.25, .25, n)], 1), fb, .0022+.011*r_.random(n)**5, np.full(n, .8), HW_.m_foamdrop(), [(-14, 44)], shrink=False)      # the falls come apart into drops
n = 420_000; x_, X_, D_, Z_, r_ = over_rim(n, 22); fb = r_.uniform(-12, 34, n); an = r_.uniform(0, 2*np.pi, n); sp = r_.random(n)**.8*2.6; fx.ballistic(P+"mist", wc, np.stack([X_+r_.normal(0, .12, n), -D_*1.12-.35+r_.normal(0, .15, n), np.full(n, .03)], 1), np.stack([np.cos(an)*sp, np.sin(an)*sp-1.6, 1.+3.4*r_.random(n)**1.6], 1), fb, .0015+.0035*r_.random(n)**4, r_.uniform(.4, 1.2, n), HW_.m_foamdrop(), [(-12, 47)], shrink=False, drag=2.2, grav=2.6)      # fine mist where they hit the floor
n = 420_000; x_, xs, D_, Z_, r_ = over_rim(n, 12); fb = r_.uniform(-14, 34, n); yb = -(np.interp(xs, sx, sD)*1.1+.45)+r_.normal(0, .16, n); an = r_.uniform(0, 2*np.pi, n); sp = r_.random(n)**1.6*2.2; fx.ballistic(P+"rimsplash", wc, np.stack([xs, yb, np.full(n, .02)], 1), np.stack([np.cos(an)*sp, np.sin(an)*sp-1.3, .5+3.6*r_.random(n)**2.2*(.5+.9*np.sin(xs*1.9+fb*.16)**2)], 1), fb, .003+.013*r_.random(n)**4, r_.uniform(.25, .75, n), HW_.m_foamdrop(), [(-14, 47)], shrink=False)      # splashes where the water hits the floor
say("water")
# ---------------------------------------------------------------- camera
K = [(-29, (.9, -34.2, 2.7), (.6, 0, 6.1), 24), (1, (.5, -28.4, 2.35), (.35, 0, 7.2), 24), (24, (.3, -27.6, 2.1), (.3, 0, 8.4), 24), (34, (.1, -27.4, 1.95), (.15, 0, 11.2), 23), (40, (0, -27.2, 1.95), (0, 0, 10.0), 22), (46, (-.2, -26.6, 1.9), (0, 0, 6.4), 22), (52, (-1.9, -20.6, 1.35), (1.0, -6, 3.8), 19, -5), (58, (-3.2, -14.4, 1.45), (2.2, -7.2, 4.9), 17, -12), (64, (-1.9, -12.9, 2.5), (4.6, -7.6, 5.4), 17, -16), (70, (.7, -12.2, 5.0), (6.6, -7.4, 5.0), 17, -4), (76, (.2, -11.6, 7.0), (7.4, -7.6, 4.3), 17, 10), (84, (-.6, -14.8, 6.4), (6.4, -7.6, 3.6), 17, 17), (91, (.3, -23.4, 5.6), (4.6, 0, 4.6), 18, 18), (98, (-.4, -32.2, 5.0), (-.6, 0, 6.2), 18, 11), (105, (-.5, -36.6, 4.8), (-1.2, 0, 7.2), 18, -5), (111, (0, -38.6, 4.6), (0, 0, 7.4), 18), (120, (0, -38.8, 4.8), (0, 0, 7.8), 21)]
pose = gate.path([(k[0], k[1], k[2], k[3], k[4] if len(k) > 4 else 0) for k in K])
def cam_pose(f):
    if f <= 114: return pose(f)
    ww = 14+(7.6-14)*gate._ease((f-116)/26.); ap = (Vector((0, -gate.distance(f, X, ww), WC.z)), gate.look_quat((0, 1, 0)), 24.); return gate.mix(pose(min(f, 120)), ap, (f-114)/17.)
gate.bake_camera(cam, cam_pose, -30, 151)
# 42-48: the crest hits the lens: white water, thrown at us and past us (runs on the clock of the water)
r_ = np.random.default_rng(44); m = 11_000; k_ = 120; n = m*k_; C0 = np.array(cam_pose(44)[0]); fb = r_.uniform(tau(41), tau(47), m); q0 = np.stack([r_.normal(0, 1.6, m), r_.uniform(.8, 5.5, m), r_.normal(.5, 1.6, m)], 1); vq = np.stack([q0[:, 0]*2.4+r_.normal(0, 1.8, m), -r_.uniform(5, 15, m), q0[:, 2]*2.4+r_.normal(.8, 1.8, m)], 1); lq = r_.uniform(.12, .42, m); wq = .008+.09*r_.random(m)**2
R_ = lambda a: np.repeat(a, k_, 0); u_ = r_.random(n)**1.4; vq = R_(vq)*(1-.42*u_)[:, None]+r_.normal(0, .22, (n, 3))*(.3+u_)[:, None]; q0 = R_(q0)+r_.normal(0, 1, (n, 3))*(R_(wq)*(.4+u_))[:, None]      # strings and sheets of drops, long in the direction they fly
fx.ballistic(P+"hit", wc, C0+q0, vq, R_(fb), .0025+.012*r_.random(n)**3.2, R_(lq)*r_.uniform(.8, 1.1, n), HW_.m_foamdrop(), [(41, 60)], shrink=False, clock=(tau, 40, 65), amax=.0052, clear=.0125, vary=True, thin=((44, 1.), (45, .46), (46, .30), (47, .24), (48, .38), (49, .75), (62, .85)), free=(bpy.data.objects[P+"bench_e11"], 47, 52))
fx.add_breach(wc, C0); fx.add_film()
# ---------------------------------------------------------------- light on the wave
q = H["lights"]; c = col(P+"lights")
key = lamp(P+"key", "SPOT", (3.5, -31, 17.2), (-1., -7, 7.5), 20000, (1., .83, .62), c, size=.35, spot=52, blend=.8)
rim = lamp(P+"rim", "AREA", (6.5, -1.6, 17.6), (-1, -9, 11), 9000, (.62, .80, 1.), c, size=3., size_y=1.2, spread=120); rim.visible_camera = False
glow = lamp(P+"glow", "AREA", (.6, -.30, 7.6), (.6, -10, 8.2), 2100, (1., .86, .66), c, size=12.4, size_y=7.6, spread=150); glow.visible_camera = glow.visible_glossy = False      # the picture shines from behind through the wave
# lights that only the water sees.  "through" throws no shadows: it reaches the front skin from behind, so tons of water glow like glass
none = bpy.data.collections.new(P+"nothing")
def only_water(l, shadow=True, gloss=False):
    l.light_linking.receiver_collection = wc; l.visible_camera = l.visible_transmission = False; l.visible_glossy = gloss
    if not shadow: l.light_linking.blocker_collection = none
    return l
low = only_water(lamp(P+"low", "AREA", (-3., -1.2, 3.6), (-2., -20, 3.4), 900, (.45, .92, 1.), c, size=7., size_y=3., spread=120), False); low.light_linking.receiver_collection = body      # not the foam: a light without shadows makes the claws flat
def keyed(l, K):
    for f, e in K: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    return l
only_water(rim, gloss=True); only_water(glow)
fill = only_water(lamp(P+"fill", "AREA", (3.2, -26.5, 3.2), (.5, -6, 12.5), 900, (.80, .92, 1.), c, size=5., size_y=2.5, spread=90), gloss=True); keyed(fill, [(1, 900), (24, 1000), (38, 1000), (44, 1100), (50, 420), (58, 260), (150, 260)])
thru = only_water(lamp(P+"through", "AREA", (-1.5, -3., 15.5), (.3, -22, 4.5), 1500, (.55, .95, 1.), c, size=9., size_y=5., spread=120), False); thru.light_linking.receiver_collection = body; keyed(thru, [(1, 1000), (24, 1500), (36, 2600), (42, 5200), (47, 5200), (50, 700), (54, 420), (88, 380), (150, 380)])
keyed(low, [(1, 260), (24, 420), (33, 1000), (40, 1400), (44, 2200), (47, 1600), (50, 300), (56, 240), (88, 260), (150, 260)])
hitl = only_water(lamp(P+"hitlight", "AREA", (.8, -28.6, 5.2), (0, -22, 2.6), 0, (.86, .96, 1.), c, size=3.4, size_y=2.4, spread=140)); keyed(hitl, [(1, 0), (39, 0), (42, 2600), (45, 2400), (46, 3300), (47, 2600), (48, 1000), (55, 160), (64, 0)])
hitt = only_water(lamp(P+"hittop", "AREA", (.6, -21.8, 6.4), (0, -27, 1.6), 0, (.96, .97, 1.), c, size=4.5, size_y=3., spread=150)); keyed(hitt, [(1, 0), (38, 0), (42, 5200), (45, 5200), (46, 8200), (47, 6500), (48, 1900), (54, 300), (62, 0)])      # light from above and ahead: the drops shine
# ---------------------------------------------------------------- slow motion: drops round the lens
ax_ = {round(cam_pose(f)[0].y, 1): (cam_pose(f)[0].x, cam_pose(f)[0].z) for f in range(42, 74)}; ys_ = sorted(ax_)
fx.add_lens_drops(wc, lambda y: ax_[min(ys_, key=lambda v: abs(v-y))], n=300, yr=(-25.4, -11.))
fx.sweep_furniture(H); say("furniture")
# ---------------------------------------------------------------- frames rattle when the flood runs past
import numpy as np
for i, (r, k_, sd, k, w, h) in enumerate(H["pics"]):
    if k > 5: continue
    y = bay_y(k); t0 = fx.front_time(y); f0 = next(f for f in range(1, 151) if tau(f) >= t0); rr = np.random.default_rng(i); a1, a2_ = rr.uniform(.02, .05, 2); r0 = r.rotation_euler.copy(); l0 = r.location.copy()
    for f in range(f0-1, min(151, f0+48)): u = f-f0; e = max(0, min(1, u/2))*math.exp(-u/15.); r.rotation_euler = (r0.x+a1*e*math.sin(u*1.9+i), r0.y+a2_*e*math.sin(u*2.3+i*2), r0.z); r.location = l0+Vector((-sd*.06*e*abs(math.sin(u*2.1+i)), 0, 0)); r.keyframe_insert("rotation_euler", frame=f); r.keyframe_insert("location", frame=f)
# ---------------------------------------------------------------- side pictures wake up
ec = col(P+"escape"); fx.add_sunflowers(H, ec, 76, size=1.9); say("sunflowers")
def home(key): r = H["pic_"+key]; sd, k = next((sd, k) for a_, k2, sd, k, w, h in H["pics"] if a_ == r); return Vector((sd*(HW-.25), bay_y(k), r.location.z)), sd
PCS = os.environ.get('PIECES', '1') == '1'; import pieces as pc
def arc(o, p0, p1, p2, t0, t1, f1, size, ax, w, spin0=Quaternion()):
    """out of the picture along a curve, then on"""
    p0, p1, p2 = map(Vector, (p0, p1, p2)); ax = Vector(ax).normalized()
    def fn(f): u = max(0, (f-t0)/(t1-t0)); p = p0*(1-u)**2+p1*2*u*(1-u)+p2*u*u if u < 1 else p2+(p2-p1)*2*(u-1); return p, Quaternion(ax, w*max(0, f-t0)/30.) @ spin0, size*min(1, max(.001, u*3.5))
    fx.key_path(o, fn, t0-1, f1); (fx.key_vis(o, [(t0, f1)]) if o.type != 'EMPTY' else None); return o
st = si.star(); p0, sd = home("starry"); rn = np.random.default_rng(3); face = Quaternion() if PCS else Quaternion((1, 0, 0), math.pi/2)
for i in range(11):
    sz = .42*[1.7, 1.45, 1.15, 1.3, .95, .85, 1.0, .75, .65, .8, .6][i]; q0 = p0+Vector((0, rn.uniform(-2.2, 2.2), rn.uniform(-1.2, 1.6))); t0 = 82+i*2; o = pc.star(P+"star%d" % i, ec, "star_l" if i in (0, 3) else "star_m") if PCS else obj(P+"star%d" % i, st, ec)
    arc(o, q0, q0+Vector((-4.5-rn.uniform(0, 3), rn.uniform(-3, 1), rn.uniform(1, 4))), Vector((rn.uniform(-7.5, 7), rn.uniform(-30, -12), rn.uniform(5.5, 13.5))), t0, t0+32, 150, sz, (rn.normal(0, .25), 1, rn.normal(0, .25)), rn.uniform(-3, 3), face)
    if i < 6: l = lamp(P+"starl%d" % i, "POINT", (0, 0, 0), (0, 0, -1), 520, (1., .62, .22), ec, size=.4); l.parent = o; l.rotation_euler = (0, 0, 0); l.location = (0, -.5, 0) if PCS else (0, 0, .5); l.visible_camera = False; l.data.keyframe_insert("energy", frame=t0+8); l.data.energy = 0; l.data.keyframe_insert("energy", frame=t0)
p0, sd = home("lilies"); li, pa = si.lily(), si.pad()
for i in range(12): q0 = p0+Vector((0, rn.uniform(-2, 2), rn.uniform(-1.6, .6))); t0 = 86+i*2; o = (pc.lily(P+"lil%d" % i, ec, i, 1, None, ("pale", "rose", "white", "yellow")[i % 4]) if i % 3 else pc.pad(P+"lil%d" % i, ec, i)) if PCS else obj(P+"lil%d" % i, li if i % 3 else pa, ec); arc(o, q0, q0+Vector((-3-rn.uniform(0, 3), rn.uniform(-4, 0), rn.uniform(1, 3.5))), Vector((rn.uniform(-2, 7), rn.uniform(-33, -17), rn.uniform(1.6, 3.4))), t0, t0+34, 150, rn.uniform(.8, 1.5)*(1 if i % 3 else 1.5), rn.normal(0, 1, 3), rn.uniform(-3, 3))
p0, sd = home("scream")
def redband(u, i): a0 = p0+Vector((.1, .5-i*.9, 1.0-i*.8)); x = a0.x+(4.6-1.2*i)*math.sin(u*2.2); return (x+.5*math.sin(u*9+i*2), a0.y+3*u-34*u*u, a0.z+5.4*math.sin(u*1.9)*(.8+.35*i)+.45*math.sin(u*11+i*2)), (0, .35+.3*math.sin(u*5+i), 1.)
for i in range(0):                                                              # taken out (director 18:09: looks like plastic)
    if PCS: pc.band(P+"red%d" % i, ec, [redband(u, i)[0] for u in np.linspace(0, 1, 60)], 1.5-.6*i, 1, .05, i, [(86+3*i, 0.), (114+4*i, 1.)]); continue
    o = obj(P+"red%d" % i, si.ribbon(P+"red%d" % i, lambda u, i=i: redband(u, i), 2.1-.4*i, si.m_glow("red"), 260), ec); g, gi, go = HW_._gn(P+"redgrow%d" % i); ix = node(g, "GeometryNodeInputIndex"); de = node(g, "GeometryNodeDeleteGeometry", {0: gi.outputs[0]}); gr = HW_.curve_value(g, "grow", lambda f: 260*min(1, max(0, (f-86-3*i)/36.))**.8, 84, 126); put(g, (E(g, ix.outputs[0])/9.).gt(gr), de.inputs["Selection"]); g.links.new(de.outputs[0], go.inputs[0]); o.modifiers.new("grow", "NODES").node_group = g; fx.key_vis(o, [(87+3*i, 150)])
rl = lamp(P+"redl", "POINT", tuple(p0+Vector((3., -2, 3))), (0, -13, 0), 0, (1., .14, .03), ec, size=1.2); rl.visible_camera = False; rl.data.keyframe_insert("energy", frame=108); rl.data.energy = 0; rl.data.keyframe_insert("energy", frame=88)
say("escapes")
# ---------------------------------------------------------------- the boat, over the lens
bo = pc.boat(P+"boat", wc, 12.) if PCS else obj(P+"boat", si.boat(12.), wc); BS = 1.15; qb = Quaternion((0, 0, 1), -math.pi/2)
BKEYS = ((95, 0., 8.5, 5.4, 0, 4, 0), (102, .3, -4, 5.2, 8, 14, -6), (108, 1.3, -13, 4.0, 14, 7, -12), (114, 2.7, -23.5, 3.4, 9, -5, -14), (119, 3.6, -34, 2.9, 2, 5, -8), (125, 4.0, -50, 2.6, -4, 0, 0))
def smooth_keys(K):
    """C1 curve through (frame, values...)"""
    F = [k[0] for k in K]; n = len(K); sl = []
    for i in range(n):
        a, b = K[max(0, i-1)], K[min(n-1, i+1)]
        if i in (0, n-1): sl.append([(q-p)/(b[0]-a[0]) for p, q in zip(a[1:], b[1:])]); continue
        c = K[i]; h0, h1 = c[0]-a[0], b[0]-c[0]; sl.append([((m-x)/h0*h1+(z-m)/h1*h0)/(h0+h1) for x, m, z in zip(a[1:], c[1:], b[1:])])
    def fn(f):
        f = min(max(f, F[0]), F[-1]); i = min(n-2, max(k for k in range(n) if F[k] <= f)); h = F[i+1]-F[i]; u = (f-F[i])/h; return [(2*u**3-3*u*u+1)*p+(u**3-2*u*u+u)*h*a+(3*u*u-2*u**3)*q+(u**3-u*u)*h*b for p, q, a, b in zip(K[i][1:], K[i+1][1:], sl[i], sl[i+1])]
    return fn
BP_ = smooth_keys(BKEYS)
def boat(f): x, y, z, yw, pt, rl = BP_(f); return Vector((x, y, z)), Quaternion((0, 0, 1), math.radians(yw)) @ Quaternion((1, 0, 0), -math.radians(pt)) @ Quaternion((0, 1, 0), math.radians(rl)) @ qb, BS
fx.key_path(bo, boat, 95, 124); [fx.key_vis(o_, [(97, 124)]) for o_ in [bo, *bo.children_recursive] if not o_.hide_render]
rb = np.random.default_rng(9); n = 130_000; fb = rb.uniform(100, 124, n); u_ = rb.uniform(-.5, .5, n); BP = [boat(f)[0] for f in range(99, 126)]; BP = np.array([tuple(p) for p in BP]); at = lambda f: np.stack([np.interp(f, np.arange(99, 126), BP[:, k]) for k in range(3)], 1); vb = (at(fb+.5)-at(fb-.5))*30
sd_ = rb.choice((-1, 1), n); p_ = at(fb)+np.stack([sd_*rb.uniform(.35, 1.0, n), -u_*16, rb.uniform(-.35, .5, n)], 1); v_ = vb*rb.uniform(.25, .8, n)[:, None]+np.stack([sd_*rb.uniform(0, 4.5, n), rb.normal(0, 1.5, n), rb.normal(.6, 1.6, n)], 1); fx.ballistic(P+"boatspray", wc, p_, v_, fb, .004+.014*rb.random(n)**4, rb.uniform(.4, 1.3, n), HW_.m_foamdrop(), [(99, 150)], shrink=False)
n = 90_000; fb = rb.uniform(104, 143, n); xs = rb.uniform(-6.8, 6.8, n); st_ = np.sin(xs*2.1)*.5+np.sin(xs*5.3+1)*.3; fx.ballistic(P+"curtain", wc, np.stack([xs, np.full(n, -.4), 11.7+rb.normal(0, .06, n)], 1), np.stack([rb.normal(0, .12, n), -2.6-1.5*st_-rb.uniform(0, .5, n), rb.normal(.2, .2, n)], 1), fb, .004+.016*rb.random(n)**4, np.full(n, 1.7), HW_.m_foamdrop(), [(104, 150)], shrink=False, drag=.12)
fx.add_shafts(c, [(-31, 150)]); fx.wet_floor()
# ---------------------------------------------------------------- the gate: the empty sea picture becomes a window
fx.key_vis(H["wave_canvas"], [(-31, 105)])
root, win, rm = gate.add_gate(X, WAVE_C, size=(WO, WH), normal=(0, -1, 0), up=(0, 0, 1), rim=None, open=106, cam=cam)
gate.add_paint(cam, 1, .55)
look.apply(s, "hall"); s["hall_built"] = time.strftime("%H:%M"); s.frame_set(1); say("all")
if OUTF != "nosave": bpy.ops.wm.save_as_mainfile(filepath=OUTF, compress=True); say("saved "+OUTF)

"""Real dust: relit volumetric puffs (shared/puffs.py) on the bow wave, round the rising horse, in the hit, and out of every joint when the rings slam home."""
from rk_lib import *
import puffs, rk_sand, rk_fort, rk_horse
LK = dict(sun=tuple(SUN), sun_energy=4.7, sun_color=(1., .86, .66), sky=(.36, .37, .40))
def _fin(o, a, b): visible(o, a, b); return o
def bow(cam, n=250):
    g = np.random.default_rng(201); b = g.uniform(606, 812, n); u = np.sign(g.uniform(-1, 1, n))*(.17+.57*g.random(n)**.8); x, y, nx, ny, h, _ = rk_sand.crest(u); fy = np.array([F(k) for k in b]); p = np.stack([x+nx*9, y+ny*9+fy, h*g.uniform(.65, 1., n)], 1)+g.normal(0, 1.5, (n, 3)); k = g.uniform(.35, 1., n)
    v = np.stack([nx*.95*k, ny*.95*k+.35, .95*k*(h/26)], 1); return _fin(puffs.puffs("RK_dust_bow", cam, p, v, b, g.uniform(38, 74, n), g.uniform(9, 15, n), g.uniform(32, 62, n), kind="dust", density=.36, a0=.62, drag=.045, stretch=1.25, ground=0., near=9., seed=5, **LK), FIRST, HIT+24)
def trail(cam, n=70):
    g = np.random.default_rng(202); b = g.uniform(560, 811, n); s = g.choice([-1, 1], n); p = np.stack([s*g.uniform(26, 50, n), np.array([F(k) for k in b])-g.uniform(0, 40, n), g.uniform(2, 9, n)], 1); v = np.stack([s*g.uniform(.05, .4, n), g.uniform(.0, .5, n), g.uniform(.05, .3, n)], 1)
    return _fin(puffs.puffs("RK_dust_trail", cam, p, v, b, g.uniform(90, 170, n), g.uniform(12, 20, n), g.uniform(50, 95, n), kind="dust", density=.34, a0=.6, drag=.03, ground=0., near=14., seed=6, **LK), 724, HIT+30)
def rise(cam, n=64, m=110):
    g = np.random.default_rng(203); b = g.uniform(749, 794, n); a = g.uniform(0, 2*pi, n); p = np.stack([np.cos(a)*32, np.sin(a)*32+np.array([rk_horse.YH(k) for k in b]), g.uniform(0, 14, n)], 1); v = np.stack([np.cos(a)*.55, np.sin(a)*.55+.8, g.uniform(.35, 1.5, n)], 1)
    _fin(puffs.puffs("RK_dust_rise", cam, p, v, b, g.uniform(40, 70, n), g.uniform(8, 16, n), g.uniform(40, 80, n), kind="dust", density=.34, a0=.74, drag=.05, ground=0., near=12., stretch=1.4, seed=7, **LK), 752, HIT+20)
    q, N = rk_horse._src(m, g, -.2, .8); b = g.uniform(757, 796, m); p = rk_horse._pose_np(q, b)+N*np.array([-1, -1, 0])*1.5; v = np.stack([g.normal(0, .12, m), np.full(m, 1.35), -g.uniform(.5, 1.6, m)], 1)
    return _fin(puffs.puffs("RK_dust_shed", cam, p, v, b, g.uniform(26, 46, m), g.uniform(4, 8, m), g.uniform(16, 32, m), kind="dust", density=.12, a0=.78, drag=.012, near=8., stretch=1.6, seed=8, **LK), 757, HIT+20)
def hit(cam, n=125):
    g = np.random.default_rng(204); fr = np.arange(HIT-1, SNAP+14); K = rk_horse.TK; ck = np.interp(fr, [k[0] for k in K], [k[1] for k in K]); th = g.uniform(.05, pi-.05, n); s = g.uniform(.8, 3.6, n)*(1-.35*np.abs(np.cos(th))*(g.random(n) < .5)); p = np.stack([np.cos(th)*20+g.normal(0, 5, n), -20+g.normal(0, 6, n), g.uniform(0, 8, n)], 1); v = np.stack([np.cos(th)*s, g.normal(.2, .8, n), np.sin(th)*s*.62+.1], 1)
    return _fin(puffs.puffs("RK_dust_hit", cam, p, v, g.uniform(-.5, 3.5, n), g.uniform(26, 60, n), g.uniform(5, 10, n), g.uniform(30, 66, n), kind="dust", frames=fr, clock=ck, density=.60, a0=.25, drag=.075, ground=0., near=16., stretch=1.2, seed=9, **LK), HIT, SNAP+8)
def snap(cam, per=15):
    g = np.random.default_rng(205); C = rk_fort.courses()[1:-1]; P, V, B = [], [], []
    for z in C:
        a = g.uniform(0, 2*pi, per); r = float(rk_fort.rad(z)); sp = g.uniform(.35, 1.1, per); P.append(np.stack([np.cos(a)*r, np.sin(a)*r, np.full(per, z)], 1)); V.append(np.stack([np.cos(a)*sp, np.sin(a)*sp, g.normal(.05, .08, per)], 1)); B.append(np.full(per, rk_fort.lock_frame(z)+.2)+g.uniform(0, 1.2, per))
    a = g.uniform(0, 2*pi, 60); P.append(np.stack([np.cos(a)*31, np.sin(a)*31, np.full(60, 1.)], 1)); sp = g.uniform(.8, 2.2, 60); V.append(np.stack([np.cos(a)*sp, np.sin(a)*sp, g.uniform(.05, .3, 60)], 1)); B.append(g.uniform(SNAP+4, SNAP+7, 60)); P, V, B = np.concatenate(P), np.concatenate(V), np.concatenate(B); n = len(P); s1 = g.uniform(7, 14, n); s1[-60:] *= 2.6
    return _fin(puffs.puffs("RK_dust_snap", cam, P, V, B, g.uniform(12, 24, n), g.uniform(1., 2.2, n), s1, kind="dust", density=.44, a0=.25, drag=.13, ground=0., near=8., seed=10, **LK), SNAP+3, SNAP+42)
def all_(cam): bow(cam); trail(cam); rise(cam); hit(cam); snap(cam)

"""The sea climbs the walls and runs round the hall as a breaking wave, storm frames 1470..1604 forward and RW..SW-1 backward, each at its own exact storm second.
python storm2.py dx tag first_export last_export step [resume 0|1]     same start and forces as worlds/hall/sim/storm_sim.py, finer solver"""
import sys; A = sys.argv[1:]; sys.argv = sys.argv[:1]
from liq import *
import json, out
from wave_sim import CACHE, HERE
import re
_t = open("D:/Blender Videos/museum/worlds/storm/build.py", encoding="utf8").read(); _l = [q for q in _t.splitlines() if q.startswith("FZ, RW, HM")][0]; _i = _t.index("def S(f):"); _ns = {}; exec(_l+"\n"+_t[_i:_t.index("FR = [f for f")], _ns); Sf, FZ, RW, HM = _ns["S"], _ns["FZ"], _ns["RW"], _ns["HM"]      # the clock itself comes out of version 1
START, TB = 5.05, 10.20; SW = next(f for f in range(RW, HM+1) if Sf(f) < 5.33)
if __name__ == "__main__":
    DX = float(A[0]); TAG = A[1]; F0, F1, ST_ = int(A[2]), int(A[3]), int(A[4]); RES = len(A) > 5 and A[5] == "1"; T0 = time.time(); D_ = CACHE+"/"+TAG; os.makedirs(D_, exist_ok=True); CAM = json.load(open(HERE+"/data/cam_storm.json")); OUT = HERE+"/tests/sim_"+TAG; os.makedirs(OUT, exist_ok=True)
    J = [(Sf(f), f) for f in range(F0, min(F1, 1617)+1, ST_)]+[(Sf(f), f) for f in range(max(F0, 1677), min(F1, SW-1)+1, ST_)]; J.sort(); LEFT = [j for j in J if not os.path.exists(D_+"/s_%04d.w" % j[1])] if RES else J; print("STORM %d moments, storm seconds %.2f .. %.2f" % (len(J), J[0][0], J[-1][0]), flush=True)
    k = (.1/DX)**3; XB, ZT = 21., 30.; S = Liq((-XB, -47.5, 0), (XB, -.4, ZT), DX, cap=int(min(70e6, 25e6*k+1e6)), fcap=int(min(20e6, 9e6*k**.67)), mode=2, A=(0, 0, 9.2), Bp=(0, 0, 0), C=(9.81, 0, 1.45)); X, Y, Z = S.cells(); q = S.solid_np
    xv = np.where(Z < 12.7, 9.85, np.where(Z < 18.4, 9.75-(9.75-5.2)*(1-np.sqrt(np.clip(1-((Z-12.7)/5.7)**2, 0, 1))), 5.2*np.sqrt(np.clip(1-((Z-18.4)/2.5)**2, 0, 1)))); q0 = q.copy(); q |= np.broadcast_to(np.abs(X) > xv, q.shape).astype(np.uint8); S.commit(); S.iters = 50; S.shr = float(os.environ.get('SHR', '.25')); S.flip = .80; S.aff = .85; S.vmax = 26.
    S.air = (.20, .25, .9); S.drag = .25; S.emit = dict(rate=float(os.environ.get("RATE", "12"))*(DX/.1)**3, tlo=4., thi=16., vlo=8., vhi=20., crest=1.2, maxper=4); CR = float(os.environ.get('CREST', '1.25')); SPD = float(os.environ.get('SPD', '11.5')); ck = D_+"/state.npz"; op = False
    ss = lambda a, b, x: (lambda u: u*u*(3-2*u))(min(1., max(0., (x-a)/(b-a))))
    if RES and os.path.exists(ck): S.load(ck)
    else: h0 = 2.9+.9*np.sin(X*.5+Y*.23)+.6*np.sin(Y*.6-X*.9); n = S.fill(np.broadcast_to(Z < h0, q.shape), (0., -3., 0.)); print("SEA %.0f m3, %.2f M" % (n*DX**3/8, S.N/1e6), flush=True); S.t = START
    def hook(s, dt):
        global op
        t = s.t; k = ss(5.05, 6.5, t); c = ss(6.6, 8.4, t); b = ss(TB, TB+.5, t); s.B = wp.vec3(15.*k*(1-.80*b), SPD*k*(1-.55*b), 2.0*k*(1-.35*b)); s.Cc = wp.vec3(9.81*(1-.80*k)*(1-.75*b), CR*c*(1-b), 1.45)
        if t > TB and not op: op = True; s.solid_np[:] = q0; s.commit(); print("WALLS OPEN at %.2f" % t, flush=True)
    RT = [(START+.05+1.0*i+(.0 if w else .5), w) for i in range(9) for w in (1, 0)]; RT = sorted(r for r in RT if r[0] > S.t+1e-6); w0 = lambda t: float(.5+.5*np.cos(2*np.pi*(t-START-.05)/1.0)) if t > START+.05 else 1.
    def go(T):
        while RT and RT[0][0] <= T: r, w = RT.pop(0); S.advance(r-S.t, hook) if r > S.t+1e-6 else None; S.rest(w)
        if T > S.t+1e-6: S.advance(T-S.t, hook)
    for n, (T, f) in enumerate(LEFT):
        if T < S.t-1e-4: continue
        go(T); S.compact(); D = S.skin(R=2.6, blur=2, iso=.42); C = CAM[str(f)]; S.white(); out.save(D_+"/s_%04d.w" % f, S, D, [C], dict(f=f, fl=1., w0=w0(T)))
        if n % max(1, len(LEFT)//10) == 0: p, kd, l, v = S.white(); S.look(D, (C["m"], C["lens"]), path=OUT+"/l_%04d.png" % f, white=p); print("STORM f%d S %.2f N %.2fM white %.2fM vmax %.1f steps %d total %.0fs" % (f, T, S.N/1e6, len(p)/1e6, S.maxv(), S.steps, time.time()-T0), flush=True)
        del D
        if time.time()-T0 > float(os.environ.get("MAXS", "1450")): S.save(ck, f); print("STOP for the next turn", flush=True); break
    print("DONE %.0fs  most memory on the card %.1f GB" % (time.time()-T0, wp.get_mempool_used_mem_high("cuda:0")/2**30), flush=True)

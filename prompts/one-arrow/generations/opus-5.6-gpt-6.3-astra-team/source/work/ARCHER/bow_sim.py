"""Bow + string dynamics in the bow plane (u = towards the target, w = up). 2.21 m yumi, grip below the middle.
Writes work/ARCHER/bow.npz: per film frame 0..200 node positions of limb (NB) and string (NS), world XZ, plus phases. Run: tools/q.py run -- venv/Scripts/python.exe work/ARCHER/bow_sim.py"""
import sys, os, math, numpy as np, numba as nb
sys.path.insert(0, 'core'); import path
from scipy.interpolate import PchipInterpolator, CubicSpline
L_ARROW = float(os.environ.get("L_ARROW", .992))       # point -> string contact
X_GRIP = .720; Z_AX = 1.50
# strung shape: h = distance of the belly from the string line, z along the string (0 = lower nock)
Zc = np.array([0, .03, .08, .16, .30, .48, .66, .78, .92, 1.10, 1.32, 1.54, 1.74, 1.90, 2.02, 2.09, 2.135])
Hc = np.array([0, .004, .016, .050, .106, .146, .156, .152, .158, .176, .190, .176, .132, .078, .032, .008, 0])
zz = np.linspace(0, Zc[-1], 4001); hh = PchipInterpolator(Zc, Hc)(zz); hh = np.convolve(np.pad(hh, 120, mode='reflect', reflect_type='odd'), np.hanning(241) / np.hanning(241).sum(), 'valid')
s = np.r_[0, np.cumsum(np.hypot(np.diff(zz), np.diff(hh)))]; NB = 72; S = np.linspace(0, s[-1], NB); bz = np.interp(S, s, zz); bh = np.interp(S, s, hh); ds = S[1]
bh -= bh[0] + (bh[-1] - bh[0]) * bz / bz[-1]
iG = int(np.argmin(abs(bz - .775))); LG = bz[iG]
# stiffness: thick at the grip, thin tips
r = np.where(S < S[iG], (S[iG] - S) / S[iG], (S - S[iG]) / (S[-1] - S[iG])); EI = 1. * (1 - .80 * r ** 1.6); EI[S < S[iG]] *= .92
mB = .74 * (1 - .55 * r) ; mB *= .74 / mB.sum()
NS = 65; iN = int(round((LG + .035) / bz[-1] * (NS - 1)))         # nocking point, just above the hand
@nb.njit(cache=True, fastmath=True)
def run(P, Vv, Q, U, m, ms, EI, k0, ds, ls, kax, kst, iN, iG, G, steps, dt, damp, dmpb, mode, nx, nz, marr, vn, rec, every, damp_end, nstop):
    NB = len(m); NS = len(ms); F = np.zeros((NB, 2)); H = np.zeros((NS, 2)); att = True; info = [-1.]; t = 0.; nk = 0
    for st in range(steps):
        F[:] = 0; H[:] = 0
        for i in range(NB - 1):
            dx = P[i + 1, 0] - P[i, 0]; dz = P[i + 1, 1] - P[i, 1]; L = math.sqrt(dx * dx + dz * dz); f = kax * (L - ds) / L; du = ((Vv[i + 1, 0] - Vv[i, 0]) * dx + (Vv[i + 1, 1] - Vv[i, 1]) * dz) / L; f += dmpb * 12 * du / L
            F[i, 0] += f * dx; F[i, 1] += f * dz; F[i + 1, 0] -= f * dx; F[i + 1, 1] -= f * dz
        for i in range(1, NB - 1):
            ax = P[i, 0] - P[i - 1, 0]; az = P[i, 1] - P[i - 1, 1]; bx = P[i + 1, 0] - P[i, 0]; bz = P[i + 1, 1] - P[i, 1]
            th = math.atan2(ax * bz - az * bx, ax * bx + az * bz); la = ax * ax + az * az; lb = bx * bx + bz * bz
            vax = Vv[i, 0] - Vv[i - 1, 0]; vaz = Vv[i, 1] - Vv[i - 1, 1]; vbx = Vv[i + 1, 0] - Vv[i, 0]; vbz = Vv[i + 1, 1] - Vv[i, 1]
            w = (-bz * vbx + bx * vbz) / lb - (-az * vax + ax * vaz) / la
            M = EI[i] / ds * (th - k0[i]) + dmpb * EI[i] / ds * 1.4e-5 * w
            fax = M * (-az) / la; faz = M * ax / la; fbx = M * (-bz) / lb; fbz = M * bx / lb
            F[i - 1, 0] -= fax; F[i - 1, 1] -= faz; F[i, 0] += fax; F[i, 1] += faz
            F[i + 1, 0] -= fbx; F[i + 1, 1] -= fbz; F[i, 0] += fbx; F[i, 1] += fbz
        for i in range(NS + 1):
            if i == 0: ax, az, vx, vz = P[0, 0], P[0, 1], Vv[0, 0], Vv[0, 1]
            else: ax, az, vx, vz = Q[i - 1, 0], Q[i - 1, 1], U[i - 1, 0], U[i - 1, 1]
            if i == NS: bx, bz, wx, wz = P[NB - 1, 0], P[NB - 1, 1], Vv[NB - 1, 0], Vv[NB - 1, 1]
            else: bx, bz, wx, wz = Q[i, 0], Q[i, 1], U[i, 0], U[i, 1]
            dx = bx - ax; dz = bz - az; L = math.sqrt(dx * dx + dz * dz); f = 0.
            if L > ls: f = kst * (L - ls) / L + .010 * kst / ls * 1e-3 * ((wx - vx) * dx + (wz - vz) * dz) / (L * L) * ls
            if i == 0: F[0, 0] += f * dx; F[0, 1] += f * dz
            else: H[i - 1, 0] += f * dx; H[i - 1, 1] += f * dz
            if i == NS: F[NB - 1, 0] -= f * dx; F[NB - 1, 1] -= f * dz
            else: H[i, 0] -= f * dx; H[i, 1] -= f * dz
        if mode == 1 and not att:                      # the string slaps the belly of the stave, it cannot pass through it
            j = 1
            for i in range(NS):
                while j < NB - 1 and P[j, 1] < Q[i, 1]: j += 1
                w = (Q[i, 1] - P[j - 1, 1]) / (P[j, 1] - P[j - 1, 1] + 1e-9); w = max(0., min(1., w)); xb = P[j - 1, 0] * (1 - w) + P[j, 0] * w - .010; e = Q[i, 0] - xb
                if e > 0: vr = U[i, 0] - (Vv[j - 1, 0] * (1 - w) + Vv[j, 0] * w); f = -4.0e4 * e - 1.5 * vr; H[i, 0] += f; F[j - 1, 0] -= f * (1 - w); F[j, 0] -= f * w
        # hand: holds the grip, stiff spring + damper on 3 nodes in place, lets it turn a little
        for i in range(iG - 1, iG + 2):
            F[i, 0] += 6.0e4 * (G[0] - P[i, 0]) * (1. if i == iG else 0.) - 60 * Vv[i, 0]; F[i, 1] += 2.0e4 * (G[1] - P[i, 1]) * (1. if i == iG else 0.) - 60 * Vv[i, 1]
        fn = H[iN, 0]
        if mode == 1 and att and fn < 0: att = False; info.append(t)
        for i in range(NB):
            for k in range(2): Vv[i, k] = (Vv[i, k] + dt * F[i, k] / m[i]) * (1 - damp * dt); P[i, k] += dt * Vv[i, k]
        for i in range(NS):
            mm = ms[i] + (marr if (mode == 1 and att and i == iN) else 0.)
            if mode == 0 and i == iN: Q[i, 0] += dt * max(-vn, min(vn, (nx - Q[i, 0]) * 400)); Q[i, 1] += dt * max(-vn, min(vn, (nz - Q[i, 1]) * 400)); U[i] = 0; continue
            for k in range(2): U[i, k] = (U[i, k] + dt * H[i, k] / mm) * (1 - (damp + damp_end) * dt); Q[i, k] += dt * U[i, k]
        t += dt
        if st % every == 0 and nk < len(rec): rec[nk, :NB] = P; rec[nk, NB:NB + NS] = Q; rec[nk, -1, 0] = t; rec[nk, -1, 1] = fn; nk += 1
    return nk, info
def turn(P): a = np.diff(P, axis=0); r_ = np.zeros(len(P)); r_[1:-1] = np.arctan2(a[:-1, 0] * a[1:, 1] - a[:-1, 1] * a[1:, 0], (a[:-1] * a[1:]).sum(1)); return r_
def main():
    T0 = 640.; EIs = float(os.environ.get("EI", 270.)); ei = EI * EIs
    P = np.c_[bh, bz].copy(); M = T0 * P[:, 0]; th = turn(P); k0 = th - M / ei * ds * (1.); 
    # sign check: string tension bends the bow further round the string: k0 is the shape without a string
    if abs(np.sum(np.abs(k0))) > 1e9: raise SystemExit
    ls = bz[-1] / (NS + 1) * .996; kst = T0 / (bz[-1] / (NS + 1) - ls); kax = 9.0e5 * 1.
    kst = 1.3e6; ls = bz[-1] / (NS + 1) - T0 / kst; kax = 5e6
    ms = np.full(NS, .016 / NS); ms[iN - 2:iN + 3] *= 1.6; ms = np.maximum(ms, 2.4e-4); Q = np.c_[np.zeros(NS), np.arange(1, NS + 1) / (NS + 1) * bz[-1]]
    off = np.array([X_GRIP - P[iG, 0], Z_AX - (LG + .035) + 0.]); P += off; Q += off; G = P[iG].copy()
    V_ = np.zeros_like(P); U = np.zeros_like(Q); dt = 3e-6; rec = np.zeros((1, NB + NS + 1, 2)); z = lambda n: np.zeros((n, NB + NS + 1, 2))
    a = (mB, ms, ei, k0, ds, ls, kax, kst, iN, iG, G); xb = Q[iN, 0]
    run(P, V_, Q, U, *a, 60000, dt, 60., 1., 0, xb, Z_AX, .0, 5., rec, 10 ** 9, 0., 0); print("brace x of the string %.3f, bow x %.3f tips z %.3f %.3f" % (Q[iN, 0], P[iG, 0], P[0, 1], P[-1, 1]))
    # draw to the first position, then slowly the last centimetres
    x1 = path.tip(1)[0] - L_ARROW; x2 = path.tip(97)[0] - L_ARROW
    run(P, V_, Q, U, *a, 700000, dt, 60., 1., 0, x1, Z_AX, 0., 2.2, rec, 10 ** 9, 0., 0)
    N = 260; D = z(N); n, _ = run(P, V_, Q, U, *a, 260 * 1500, dt, 60., 1., 0, x2, Z_AX, 0., (x1 - x2) / (1300 * 255 * dt), D, 1500, 0., 0); D = D[:n]
    print("drawn: string x %.3f, force %.0f N, tips" % (Q[iN, 0], D[-1, -1, 1]), P[0].round(3), P[-1].round(3), "speed left %.4f" % np.abs(V_).max())
    V_[:] = 0; Rr = z(9000); n, info = run(P, V_, Q, U, *a, 9000 * 7, dt, 14., 1., 1, 0, 0, float(os.environ.get("M_ARROW", .062)), 0., Rr, 7, 9., 0); Rr = Rr[:n]; t = Rr[:, -1, 0]; xn = Rr[:, NB + iN, 0]; v = np.gradient(xn, t)
    info = list(info)[1:]; k = np.searchsorted(t, info[0]) if info else len(t) - 1; print("leaves the string at t %.4f s, string x %.3f, speed %.1f m/s" % (t[k], xn[k], v[k]))
    # film frames: draw by nock position, power stroke by nock position, afterwards by the arrow clock
    F = np.arange(0, 201); out = np.zeros((len(F), NB + NS, 2)); mode = []; kb = k; fs = None
    dx = D[:, NB + iN, 0]; o = np.argsort(dx); rx = np.maximum.accumulate(xn[:k + 1])
    def at(A, q): q = min(max(q, 0), len(A) - 1.001); i = int(q); w = q - i; return A[i, :-1] * (1 - w) + A[i + 1, :-1] * w
    for f in np.arange(97, 140, .01):
        if path.tip(f)[0] - L_ARROW >= xn[k]: fs = f; break
    print("film frame of string exit: %.2f" % fs)
    def state(f):
        x = path.tip(f)[0] - L_ARROW
        if f <= 97: return at(D, np.interp(x, dx[::-1], np.arange(len(dx))[::-1]))
        if f <= fs: return at(Rr, np.interp(x, rx, np.arange(k + 1)))
        return at(Rr, np.interp(t[k] + path.ta(f) - path.ta(fs), t, np.arange(len(t))))
    for i, f in enumerate(F): out[i] = state(max(f, 1) + 0.)
    sub = np.array([state(f) for f in np.arange(97, 201, .125)])
    np.savez_compressed('work/ARCHER/bow.npz', frames=F, pos=out, sub=sub, NB=NB, NS=NS, iG=iG, iN=iN, fexit=fs, S=S, L_ARROW=L_ARROW, brace=Pstr(bh, bz), EI=ei)
    print("nock x by frame", {int(f): round(float(out[int(f), NB + iN, 0]), 3) for f in (1, 50, 97, 100, 104, 108, 112, 116, 120, 130, 150, 168)})
def Pstr(h, z): return np.c_[h + X_GRIP - h[iG], z + Z_AX - (LG + .035)]
main()

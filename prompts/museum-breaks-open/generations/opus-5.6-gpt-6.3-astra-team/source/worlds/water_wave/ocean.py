"""open sea: a real wave spectrum in tiles (deep-water dispersion), choppy, with foam that is born where the surface folds and then fades"""
import numpy as np, scipy.fft as sf
G = 9.81
class Tile:
    def __init__(s, L, N, lmin, lmax, rms, seed, wind=(1., .15), spread=2., peak=None, chop=1.):
        s.L, s.N, s.chop = L, N, chop; k = 2*np.pi*np.fft.fftfreq(N, L/N); s.kx, s.ky = np.meshgrid(k, k, indexing="ij"); K = np.hypot(s.kx, s.ky); K[0, 0] = 1; lam = 2*np.pi/K; wd = np.array(wind)/np.hypot(*wind); c = (s.kx*wd[0]+s.ky*wd[1])/K
        kp = 2*np.pi/(peak or lmax*.6); P = np.exp(-1.25*(kp/K)**2)/K**4*(np.abs(c)**spread*(np.where(c > 0, 1., .25))+.06); P *= 1/(1+np.exp(-(lam-lmin)/(lmin*.12)))*1/(1+np.exp((lam-lmax)/(lmax*.10))); P[0, 0] = 0
        r = np.random.default_rng(seed); s.h0 = np.sqrt(P)*(r.normal(size=(N, N))+1j*r.normal(size=(N, N))); s.w = np.sqrt(G*K*(1+(K*.0045)**2)); s.K = K; s.am = 1.; s.am = rms/np.std(s.at(0.)[2])
    def spec(s, t): e = np.exp(-1j*s.w*t); h = s.h0*e; return (h+np.conj(np.roll(np.flip(h), 1, (0, 1))))*s.am      # waves that run with exp(i(kx - wt))
    def f(s, a): return np.real(sf.ifft2(a, workers=8)).astype(np.float32)*s.N
    def at(s, t, jac=False):
        """moves (dx, dy, dz) at time t, and how far the surface is folded (1 = flat, < 0 = folded)"""
        h = s.spec(t); a, b = 1j*s.kx/s.K, 1j*s.ky/s.K; r = [s.f(a*h)*s.chop, s.f(b*h)*s.chop, s.f(h)]
        if jac: xx = s.f(1j*s.kx*a*h)*s.chop; yy = s.f(1j*s.ky*b*h)*s.chop; xy = s.f(1j*s.kx*b*h)*s.chop; r.append((1+xx)*(1+yy)-xy*xy)
        return r
def foam_run(T, t1, dt=1/10., back=5., lo=.45, hi=.0, decay=.55, spread=.10, M=512):
    """foam on the tile at time t1: born in the folds of the last seconds (half as fine as the waves, the lace map gives the detail)"""
    ix = np.r_[0:M//2, T.N-M//2:T.N]; g = np.ix_(ix, ix); kx, ky, K = T.kx[g], T.ky[g], T.K[g]; A = np.zeros((M, M), np.float32); t = t1-back; F = lambda a: np.real(sf.ifft2(a.astype(np.complex64), workers=4))*(M*M/T.N)
    while t < t1+1e-6:
        h = T.spec(t)[g]*T.chop*1j/K*1j; J = (1+F(h*kx*kx))*(1+F(h*ky*ky))-F(h*kx*ky)**2; b = np.clip((lo-J)/(lo-hi), 0, 1); A = np.maximum(A*np.exp(-decay*dt), b); A = A*(1-spread)+spread*.25*(np.roll(A, 1, 0)+np.roll(A, -1, 0)+np.roll(A, 1, 1)+np.roll(A, -1, 1)); t += dt
    return A.astype(np.float32)

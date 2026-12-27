"""the moon as a photograph: near side in orthographic view, craters by the real size law, low sun from the right, true relief at the shadow line. system python -> geo/moon.png (16 bit)"""
import os, math, numpy as np, numba as nb, cv2, time
os.environ.setdefault("NUMBA_NUM_THREADS", "6"); from qn_num import fbm, gn, HERE, GEO
N = 3000; T0 = time.time()
@nb.njit(cache=True, fastmath=True, parallel=True)
def base(H, M, A, N):
    for i in nb.prange(N):
        for j in range(N):
            x = (j+.5)/N*2-1; y = 1-(i+.5)/N*2; r2 = x*x+y*y
            if r2 >= 1.02: continue
            z = math.sqrt(max(0., 1-r2)); a = fbm(x*1.25+3.1, y*1.25-1.2, z*1.25+.4, 5, 301)+.20*fbm(x*6, y*6, z*6, 5, 311); m = min(1., max(0., (a-.02+.10*fbm(x*14, y*14, z*14, 5, 341))/.40)); m = m*m*(3-2*m); M[i, j] = m; A[i, j] = .16*fbm(x*5, y*5, z*5, 6, 351)+.10*fbm(x*26, y*26, z*26, 5, 361)
            H[i, j] = .0032*fbm(x*9, y*9, z*9, 6, 321)*(1-.75*m)+.0014*fbm(x*40, y*40, z*40, 4, 331)*(1-.7*m)-.0030*m
@nb.njit(cache=True, fastmath=True)
def craters(H, A, M, N, C):
    """C: x y z radius(rad) depth fresh peak"""
    for q in range(len(C)):
        cx, cy, cz, R, dp, fr, pk = C[q]; ex = R*(3.2 if fr < .5 else 9.); j0, j1 = int((cx-ex+1)/2*N), int((cx+ex+1)/2*N)+1; i0, i1 = int((1-cy-ex)/2*N), int((1-cy+ex)/2*N)+1
        for i in range(max(0, i0), min(N, i1)):
            for j in range(max(0, j0), min(N, j1)):
                x = (j+.5)/N*2-1; y = 1-(i+.5)/N*2; r2 = x*x+y*y
                if r2 >= 1: continue
                z = math.sqrt(1-r2); d = math.sqrt((x-cx)**2+(y-cy)**2+(z-cz)**2)
                if d > ex: continue
                u = d/R; ang = math.atan2(y-cy, x-cx); wob = 1+.07*gn(math.cos(ang)*2.2+cx*50, math.sin(ang)*2.2, cy*50, 7)+.035*gn(math.cos(ang)*7+cx*50, math.sin(ang)*7, cy*50, 8); u /= wob
                if u < 1: h = -dp+dp*1.22*u**(2.4 if R < .02 else 5.) ; h = max(h, -dp*.94)+(pk*dp*math.exp(-(u/.16)**2)*(1+.5*gn(x*300, y*300, z*300, 9)) if pk > 0 else 0)
                else: h = dp*.22*math.exp(-(u-1)*3.1)*(1+.4*gn(x*3/R*.4, y*3/R*.4, z, 10))
                if R > .02 and .72 < u < 1: h += dp*.06*math.sin((u-.72)*62)
                H[i, j] += h*(1-.55*M[i, j]*(R > .03))
                if fr > .5: ray = max(0., gn(math.cos(ang)*5+cx*9, math.sin(ang)*5, cy*9, 11)*1.4+.35)*math.exp(-u*.36)*min(1., u); A[i, j] += .30*ray+.22*math.exp(-u*u*.7)
                elif u < 1.15: A[i, j] += .035*math.exp(-((u-1)/.10)**2)
@nb.njit(cache=True, fastmath=True, parallel=True)
def shade(H, A, M, N, L, S):
    p = 2./N
    for i in nb.prange(1, N-1):
        for j in range(1, N-1):
            x = (j+.5)*p-1; y = 1-(i+.5)*p; r2 = x*x+y*y
            if r2 >= .9995: continue
            z = math.sqrt(1-r2); hx = (H[i, j+1]-H[i, j-1])/(2*p); hy = (H[i-1, j]-H[i+1, j])/(2*p)
            nx, ny, nz = x-hx*.9*z, y-hy*.9*z, z+(hx*x+hy*y)*.9; l = math.sqrt(nx*nx+ny*ny+nz*nz); nx /= l; ny /= l; nz /= l; mu0 = nx*L[0]+ny*L[1]+nz*L[2]; mu = max(.02, nz); g0 = x*L[0]+y*L[1]+z*L[2]
            sh = 1.
            if g0 < .45 and mu0 > 0:                                           # long shadows near the shadow line
                h0 = H[i, j]; e = g0/math.sqrt(max(1e-4, 1-g0*g0))
                for t in range(1, 90):
                    s = t*p*1.6; X, Y = x+L[0]*s, y+L[1]*s
                    if X*X+Y*Y >= .999: break
                    a, b = int((1-Y)/p), int((X+1)/p); need = h0+s*e+s*s*.5
                    if H[a, b] > need: sh = max(0., 1-(H[a, b]-need)/.0006); break
            q = min(1., max(0., (g0+.10)/.14)); mu0 = max(0., mu0)*sh*q*q*(3-2*q); S[i, j] = (2*mu0/(mu0+mu)*.62+mu0*.38)*(.155-.072*M[i, j]+.075*A[i, j])
def main():
    g = np.random.default_rng(12); H = np.zeros((N, N)); M = np.zeros((N, N)); A = np.zeros((N, N)); base(H, M, A, N); K = []
    n = 42000; R = np.minimum(.0017*(1-g.random(n))**(-1/1.85), .105); u = g.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; u[:, 2] = np.abs(u[:, 2]); o = np.argsort(-R)
    for q in o:
        i, j = int((1-u[q, 1])/2*N), int((u[q, 0]+1)/2*N); m = M[min(N-1, i), min(N-1, j)]
        if R[q] > .008 and g.random() < m*.86: continue
        fr = 1. if (.012 < R[q] < .035 and g.random() < .09) else 0.; dp = R[q]*(.20 if R[q] < .02 else .20*(.02/R[q])**.55)*g.uniform(.45, 1.1); K.append((*u[q], R[q], dp, fr, g.uniform(.4, .7) if R[q] > .026 and g.random() < .7 else 0.))
    craters(H, A, M, N, np.array(K)); print("%.1fs" % (time.time()-T0), len(K), "craters")
    L = np.array([math.sin(math.radians(58))*.93, math.sin(math.radians(58))*.37, math.cos(math.radians(58))]); L /= np.linalg.norm(L); S = np.zeros((N, N)); shade(H, A, M, N, L, S); S = np.clip(S/.185, 0, 1.6); S += .006*(np.hypot(*np.meshgrid(np.linspace(-1, 1, N), np.linspace(-1, 1, N))) < 1)
    t = M[..., None]; c = (np.array([1., .965, .90])*(1-t)+np.array([.90, .94, 1.])*t)*S[..., None]; cv2.imwrite(os.path.join(GEO, "moon.png"), (np.clip(c[..., ::-1]/1.6, 0, 1)**(1/2.2)*65535).astype(np.uint16)); cv2.imwrite(os.path.join(HERE, "work", "moon_v.png"), cv2.resize((np.clip(c[..., ::-1]*.9, 0, 1)**(1/2.2)*255).astype(np.uint8), (1100, 1100), interpolation=cv2.INTER_AREA)); print("%.1fs moon" % (time.time()-T0), "mean lit", S[S > .05].mean())
main()

"""the wave that falls on the mountain and becomes it (numpy only)"""
from wv_num import *
MH, MR = 640., 950.; MNT = np.array([40., 1980., 0.])
def fuji_h(x, y, H, R):
    r = np.hypot(x, y)/R; th = np.arctan2(y, x); k = 2.1; h = (np.exp(-k*np.maximum(r, .035))-np.exp(-k))/(1-np.exp(-k)); h = np.maximum(h, 0)
    g = np.stack([np.cos(th)*3.2, np.sin(th)*3.2, r*1.3], -1); ridg = 1-np.abs(fbm(g*2.2, 4, 31)); return H*(h+(ridg-.75)*.075*np.clip(r*5, 0, 1)*np.clip((1-r)*3, 0, 1)+.012*np.clip(1-r/.05, 0, 1)*fbm(np.stack([x/R*60, y/R*60, 0*x], -1), 2, 5))
DWAVE = Breaker(H=1180., y0=0, x0=-560., near=700, far=700, bend=0, seed=40, curl=lambda q: np.interp(q, [356, 362, 370, 380], [.93, 1.0, 1.12, 1.2]), vx=900., f0=362)
def dstate(u, y, t):
    """u, y as in Breaker. 356..363 the wave towers, falls, hits the summit at 371, its lip slides down the far flank until 380"""
    a = DWAVE.P(u, y, min(t, 374.)); X = np.interp(u, [0, .20, .30, .36, .50, .56, 1.], [-1.7, -.75, -.22, .02, .92, 1.02, 1.6])*MR; Yy = y*np.interp(u, [0, .3, .5, 1], [1., 1.02, 1.08, 1.1]); m = np.stack([X, Yy, fuji_h(X, Yy, MH, MR)-8-700*smooth(.95, 1.10, np.hypot(X, Yy)/MR)], -1)
    end = np.interp(u, [0, .30, .36, .50, .60, 1.], [372, 371, 371.5, 380, 379, 376])+np.abs(y)/1000*3; e = np.clip((t-361.5)/(end-361.5), 0, 1); e = e**2.1; q = a*(1-e)[..., None]+m*e[..., None]
    fl = fuji_h(q[..., 0], q[..., 1], MH, MR)-8-700*smooth(.95, 1.10, np.hypot(q[..., 0], q[..., 1])/MR); k = smooth(.2, .8, e)*(u < .505); q[..., 2] = np.where(u < .505, np.maximum(q[..., 2], fl*k+(1-k)*-50+np.sin(np.pi*e)*18), np.minimum(q[..., 2], 1e4)); return q, e

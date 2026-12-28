"""a white sea bird with real feathers, numpy only. bird(phase 0..1) -> verts, quads, c (0 white .. 1 grey tips). Flies to +X, 2.1 m from tip to tip, Z up. python wv_bird.py = picture"""
from wv_num import *
def _blade(root, tip, w, nrm_, sag=.05, n=7, curve=0.):
    """one feather: narrow at the quill, widest at two thirds, round tip"""
    s = np.linspace(0, 1, n)[:, None]; d = tip-root; L = np.linalg.norm(d); side = nrm(np.cross(nrm_, d)); wd = w*np.interp(s, [0, .15, .65, .9, 1], [.45, .75, 1., .72, .12]); mid = root+d*s-nrm_*(sag*L*(s**2))+side*(curve*L*s**2); k = np.array([-1, -.35, .35, 1.])[None, :, None]
    V = mid[:, None]+side*(wd[:, None]*k*.5)-nrm_*(w*.10*(k**2)); i, j = np.meshgrid(np.arange(n-1), np.arange(3), indexing="ij"); a = i*4+j; return V.reshape(-1, 3), np.stack([a, a+4, a+5, a+1], -1).reshape(-1, 4), np.repeat(s[:, 0], 4)
def bird(ph):
    a = 2*np.pi*ph; V, F, C = [], [], []; o = 0
    def add(v, f, c):
        nonlocal o; V.append(v); F.append(f+o); C.append(np.broadcast_to(c, len(v))); o += len(v)
    # body, head, beak
    xs = np.array([-.40, -.34, -.24, -.10, .04, .16, .24, .29, .34, .385, .42, .445, .50, .56]); r = np.array([.006, .030, .062, .092, .102, .088, .064, .054, .056, .050, .034, .018, .011, .002]); zc = np.array([.012, .008, 0, -.008, -.010, 0, .014, .024, .032, .034, .032, .028, .022, .012])-.02*np.cos(a)
    x = np.linspace(-.40, .56, 40); rr = np.interp(x, xs, r); rr[1:-1] = (rr[:-2]+rr[1:-1]*2+rr[2:])/4; z = np.interp(x, xs, zc); th = np.arange(16)/16*2*np.pi; v = np.stack([np.repeat(x, 16), (rr[:, None]*np.cos(th)*.92).ravel(), (z[:, None]+rr[:, None]*np.sin(th)).ravel()], -1); i, j = np.meshgrid(np.arange(39), np.arange(16), indexing="ij"); add(v, np.stack([i*16+j, i*16+(j+1) % 16, (i+1)*16+(j+1) % 16, (i+1)*16+j], -1).reshape(-1, 4), np.repeat(np.where(x > .432, 2., 0.), 16))
    u_, w_ = np.meshgrid(np.linspace(0, np.pi, 6), np.linspace(0, 2*np.pi, 9), indexing="ij"); q_ = np.stack([np.sin(u_)*np.cos(w_), np.sin(u_)*np.sin(w_), np.cos(u_)], -1).reshape(-1, 3)*.0095; i, j = np.meshgrid(np.arange(5), np.arange(8), indexing="ij"); k = i*9+j
    for sd in (1, -1): add(q_+np.array([.372, sd*.0455, .046-.02*np.cos(a)]), np.stack([k, k+9, k+10, k+1], -1).reshape(-1, 4), 3.)          # eyes
    zb = -.02*np.cos(a)
    for sd in (1, -1):
        up1 = .60*np.cos(a)+.14; up2 = up1*.45-.30*np.sin(a)-.18; fold = .30*np.clip(np.sin(a), 0, 1)               # inner wing, outer wing (lags behind), folded a little on the way up
        sh = np.array([.10, .065*sd, .045+zb]); e1 = np.array([.06+fold*.25, np.cos(up1)*sd, np.sin(up1)]); wr = sh+e1*.40; e2 = nrm(np.array([-.18-fold*1.1, np.cos(up2)*sd, np.sin(up2)])); hd = wr+e2*.20; n1 = nrm(np.cross(e1, [1, 0, 0])*-sd); n1 = n1*np.sign(n1[2]); n2 = nrm(np.cross(e2, [1, 0, 0])*-sd); n2 = n2*np.sign(n2[2])
        # arm: a padded leading edge from the shoulder over the wrist to the hand
        P = catmull(np.array([0, .5, 1, 1.5]), np.stack([sh, (sh+wr)/2+np.array([.03, 0, 0]), wr+np.array([.035, 0, 0]), hd]), np.linspace(0, 1.5, 22)); hw = np.linspace(1, 0, 22); k = np.linspace(0, 2*np.pi, 13)[:-1]; ch = .15*(.35+.65*hw)+.012; tk = .026*(.3+.7*hw)+.004; nn = np.where(np.arange(22)[:, None] < 14, n1, n2)
        v = P[:, None]+np.array([1., 0, 0])*((np.cos(k)-.55)*ch[:, None]*.5)[..., None]+nn[:, None]*((np.sin(k)*(1+.35*np.cos(k)))*tk[:, None])[..., None]; i, j = np.meshgrid(np.arange(21), np.arange(12), indexing="ij"); add(v.reshape(-1, 3), np.stack([i*12+j, i*12+(j+1) % 12, (i+1)*12+(j+1) % 12, (i+1)*12+j], -1).reshape(-1, 4), 0.)
        # flight feathers: secondaries hang backwards from the arm, primaries fan out from the hand; two rows of coverts over them
        for row, (n, ln, wd, dz) in enumerate(((24, 1., 1., 0.), (18, .52, 1.05, .010), (14, .30, 1.2, .018))):
            for q in np.linspace(0, 1, n):
                t = q*1.5; p = catmull(np.array([0, .5, 1, 1.5]), np.stack([sh, (sh+wr)/2, wr, hd]), np.array([t]))[0]; f = np.clip((t-.85)/.65, 0, 1); n_ = nrm(n1*(1-f)+n2*f); back = np.array([-1., 0, 0]); out = e2; d = nrm(back*(1-f**1.15)+nrm(out*.96+back*.18)*f**1.15); L = np.interp(q, [0, .25, .6, .8, .95, 1], [.20, .235, .26, .40, .56, .55])*ln; tip = p+d*L; w = np.interp(q, [0, .6, 1], [.062, .058, .046])*wd
                v, fc, s = _blade(p+n_*dz, tip+n_*dz, w, n_, sag=.05-.11*np.cos(a+.9)*f, curve=-.05*sd*f); add(v, fc, .75*smooth(.55, 1., s)*smooth(.70, 1., q)*(row == 0))
    for q in np.linspace(-1, 1, 9): v, fc, s = _blade(np.array([-.33, q*.018, .012+zb]), np.array([-.33-.24*(1-.12*(1-abs(q))), q*.115, .006+zb+.02*abs(q)]), .044, np.array([0, 0, 1.]), sag=.04); add(v, fc, 0.)
    V = np.concatenate(V); return V, np.concatenate(F), np.concatenate(C).astype(float)
if __name__ == "__main__":
    import cv2; from splat import splat; out = []
    for i, ph in enumerate((0, .17, .33, .5, .67, .83)):
        V, F, c = bird(ph); C = np.array([.9, -1.75, .75])*1.25; d = -C; out.append(splat([(V, F, np.array([245, 245, 245.])*(1-.6*c[F[:, 0]])[:, None])], C, cam_axes(np.arctan2(d[0], d[1]), np.arctan2(d[2], np.hypot(d[0], d[1]))), 600, 600, 32., bg=np.full((4, 4, 3), (170, 120, 60), np.uint8)))
    print(V.shape, F.shape); cv2.imwrite("tests/bird.jpg", np.vstack([np.hstack(out[:3]), np.hstack(out[3:])]))

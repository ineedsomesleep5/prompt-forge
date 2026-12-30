p="work/WORLD/ground_sim.py"; s=open(p,encoding="utf-8").read()
if "def slabs" not in s:
    s=s.replace("@nb.njit(parallel=False, fastmath=True, cache=False)","@nb.njit(nogil=True, fastmath=True, cache=True)")
    s=s.replace("stamp(H, M, G, C, ST, RN, x0, y0, r, wet); print(name, H.shape","slabs(H, M, G, C, x0, y0, r, wet); print(name, H.shape")
    s=s.replace("def sim(x0, x1,",'''def slabs(H, M, G, C, x0, y0, r, wet, w=9.):
    """stamp in slabs along x, side by side in threads; .8 m of overlap, so the borders agree"""
    import concurrent.futures as cf
    m = int(.8 / r); k = int(w / r); nx = H.shape[0]; H0, M0, G0, C0 = H.copy(), M.copy(), G.copy(), C.copy()
    def one(a):
        lo = max(0, a - m); hi = min(nx, a + k + m); sl = [Q[lo:hi].copy() for Q in (H0, M0, G0, C0)]; X0 = x0 + lo * r; ok = (ST[:, 0] > X0 - .4) & (ST[:, 0] < x0 + hi * r + .4)
        stamp(sl[0], sl[1], sl[2], sl[3], ST[ok], RN[ok], X0, y0, r, wet[lo:hi]); b = min(nx, a + k)
        for Q, q in zip((H, M, G, C), sl): Q[a:b] = q[a - lo:b - lo]
    with cf.ThreadPoolExecutor(5) as ex: list(ex.map(one, range(0, nx, k)))
def sim(x0, x1,''',1)
    open(p,"w",encoding="utf-8").write(s)
print("slabs" in s)

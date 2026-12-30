p="work/WORLD/ground_sim.py"; s=open(p,encoding="utf-8").read()
if "_nbn" not in s:
    s=s.replace("def tread(x, y):",'''@nb.njit(parallel=True, fastmath=True, cache=True)
def _nbn(x, y, o, sd, g):
    out = np.empty(x.size, np.float32)
    for k in nb.prange(x.size):
        t = 0.; a = 1.; n = 0.; f = 1.
        for q in range(o):
            X = x[k] * f + 17.3 * q; Y = y[k] * f - 9.1 * q; ix = np.floor(X); iy = np.floor(Y); u = X - ix; v = Y - iy; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); e = np.zeros(4)
            for c in range(4):
                h = (np.int64(ix + (c & 1)) * 374761393 + np.int64(iy + (c >> 1)) * 668265263 + (sd + q) * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; e[c] = ((h ^ (h >> 16)) & 0xffff) / 65535.
            t += a * (((e[0] + (e[1] - e[0]) * u) * (1 - v) + (e[2] + (e[3] - e[2]) * u) * v) * 2 - 1); n += a; a *= g; f *= 2.
        out[k] = t / n
    return out
def fbm(x, y, s=0, o=4, g=.5):                 # same numbers as ground.fbm, many times faster
    x, y = np.broadcast_arrays(np.asarray(x, np.float64), np.asarray(y, np.float64)); return _nbn(np.ascontiguousarray(x).ravel(), np.ascontiguousarray(y).ravel(), o, s, g).reshape(x.shape)
def vnoise(x, y, s=0): return fbm(x, y, s, 1)
import ground as _g; _g.fbm = fbm; _g.vnoise = vnoise
def tread(x, y):''',1)
    a=s.index('    import concurrent.futures as cf\n    with cf.ThreadPoolExecutor(2)'); b=s.index('    feet = ni')
    s=s[:a]+'''    if len(sys.argv) < 2:
        import subprocess; ps = [subprocess.Popen([sys.executable, __file__, k]) for k in ("near", "wide")]; sys.exit(max(p.wait() for p in ps))
    if sys.argv[1] == "wide": Zw, X, Y = sim(-34., 116., -62., 62., .04, "wide")
    else: sim(-9., 88., -9., 9., .01, "near")
'''+s[b:]
    s=s.replace("    feet = ni","    if sys.argv[1] == 'wide': feet = ni").replace('; os.replace("publish/world/_feet.npz", "publish/world/feet.npz")','; os.replace("publish/world/_feet.npz", "publish/world/feet.npz"); print("feet ok", round(time.time() - T0, 1)); sys.exit()')
    s=s.replace("nb.set_num_threads(6)","nb.set_num_threads(4)").replace("ThreadPoolExecutor(5)","ThreadPoolExecutor(4)")
    open(p,"w",encoding="utf-8").write(s)

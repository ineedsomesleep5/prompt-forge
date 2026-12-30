P = "{{FOLDER}}/seats/SHOPS/"
l = open(P + "lib.py", encoding="utf8").read()
def rep(t, x, y): assert t.count(x) == 1, (t.count(x), x); return t.replace(x, y)
l = rep(l, "nx=8, ny=10, corners=None, back=None):\n    \"\"\"a sheet", "nx=8, ny=10, corners=None, back=None, follow=False):\n    \"\"\"a sheet")
l = rep(l, "    if back is not None: g.add(P - (0, 0, .0006), F[:, ::-1], back, smooth=True, M=M)", '''    if back is not None:
        off = np.array([0, 0, .0006])
        if follow:                                              # the white back stays behind the print where the corner rolls over too
            q_ = P.reshape(ny + 1, nx + 1, 3); nr = np.cross(np.gradient(q_, axis=1), np.gradient(q_, axis=0)); off = (nr / (np.linalg.norm(nr, axis=2, keepdims=True) + 1e-12) * .0009).reshape(-1, 3)
        g.add(P - off, F[:, ::-1], back, smooth=True, M=M)''')
open(P + "lib.py", "w", encoding="utf8", newline="\n").write(l)
b = open(P + "back.py", encoding="utf8").read()
b = rep(b, 'uvr("posters", k), r, curl=.04, nx=8, ny=10)', 'uvr("posters", k), r, curl=.04, nx=8, ny=10, follow=True)')
b = b.replace("curl=.012, nx=6, ny=5, corners=[(0, 0)])", "curl=.012, nx=6, ny=5, corners=[(0, 0)], follow=True)").replace("nx=4, ny=12, corners=[(0, 0), (1, 0)])", "nx=4, ny=12, corners=[(0, 0), (1, 0)], follow=True)").replace("nx=4, ny=12, corners=[(0, 1)])", "nx=4, ny=12, corners=[(0, 1)], follow=True)")
b = rep(b, 'litter(g, M, .1, -.35, r, 9, (.7, .3), ("receipt", "paper", "token")); g.put("SHOPS_BOOTH_body", c)', 'litter(g, M, .1, -.35, r, 9, (.7, .3), ("receipt", "token", "token", "tag")); litter(g, M, .30, -.42, r, 2, (.5, .15), ("paper",)); g.put("SHOPS_BOOTH_body", c)')
open(P + "back.py", "w", encoding="utf8", newline="\n").write(b); print("follow in back.py:", b.count("follow=True"))

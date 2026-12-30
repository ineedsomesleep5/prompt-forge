p="work/WORLD/ground_sim.py"; s=open(p,encoding="utf-8").read()
s=s.replace("wa = np.clip(act * 1.6, 0, 1); Hs = H + wa * (np.minimum(H, f(H, .055) + .010) - H); Hs = Hs + wa * (np.maximum(Hs, f(Hs, .07) - .030) - Hs)",
 "wa = np.clip(f(act, .10) * 2.4 - .25, 0, 1); lo1 = f(np.minimum(H, .10), .05); Hs = H + wa * (np.minimum(H, lo1 + .012 + .010 * np.tanh((H - lo1) / .05)) - H); Hs = Hs + wa * (np.maximum(Hs, f(Hs, .07) - .030) - Hs)")
s=s.replace("e = ss(52, 57.5, x + 1.6 * n) * (1 - ss(77.6, 79.8, x + .8 * n))","q = fbm(y / 6.5, x / 9, 44, 4); e = ss(50.5, 58.5, x + 2.2 * n + 3 * q) * (1 - ss(76.8, 81.2, x + 1.1 * n + 5.5 * q * ss(.8, 3.5, r)))")
s=s.replace(".62 * ss(78.2, 80.2, x)",".55 * ss(77.5, 81.0, x)")
open(p,"w",encoding="utf-8").write(s)
p="work/WORLD/build_ground.py"; s=open(p,encoding="utf-8").read()
if "NEAR" not in s:
    a=s.index('part("WG_a"'); b=s.index('part("WG_d"')
    s=s[:a]+'''# NEAR: three grids (1, 2, 4 cm) welded into one skin; odd border points of the finer grid lie on the coarser edge, so nothing gapes
d = D["near"]; r = .01; zz = d["z"]; CH = np.stack([d[n] / np.float32(255) for n in ("mud", "snow", "wat", "comp")], -1); ny = zz.shape[1]; ix = lambda v: int(round((v + 9) / r))
def sew(x0, x1, y, st, ax=0):            # line of the fine grid along a coarse edge
    if ax == 0: i = np.arange(ix(x0), ix(x1) + 1, st); j = np.full(len(i), ix(y))
    else: j = np.arange(ix(x0), ix(x1) + 1, st); i = np.full(len(j), ix(y))
    z = zz[i, j].copy(); z[1:-1:2] = (z[:-2:2] + z[2::2]) / 2; zz[i, j] = z
for y in (-1.52, 1.52): sew(24, 84, y, 1)
for x in (24, 84): sew(-1.52, 1.52, x, 1, 1)
for y in (-4, 4): sew(-9, 87.96, y, 2)
Q = []
for (x0, x1, y0, y1, st, h) in ((24, 84, -1.52, 1.52, 1, None), (-9, 87.96, -4, 4, 2, (24, 84, -1.52, 1.52)), (-9, 87.96, -8.96, 8.96, 4, (-9, 88, -4, 4))):
    I = np.arange(ix(x0), ix(x1), st); J = np.arange(ix(y0), ix(y1), st); II, JJ = np.meshgrid(I, J, indexing="ij")
    if h: k = ~((II >= ix(h[0])) & (II < ix(h[1])) & (JJ >= ix(h[2])) & (JJ < ix(h[3]))); II, JJ = II[k], JJ[k]
    II, JJ = II.ravel(), JJ.ravel(); Q.append(np.stack([II * ny + JJ, (II + st) * ny + JJ, (II + st) * ny + JJ + st, II * ny + JJ + st], 1))
q = np.concatenate(Q); u, q = np.unique(q, return_inverse=True); q = q.reshape(-1, 4).astype(np.int32); i, j = np.divmod(u, ny); V = np.stack([-9 + i * r, -9 + j * r, zz[i, j]], 1).astype(np.float32)
me = bpy.data.meshes.new("WG_near"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
at = me.attributes.new("g", 'FLOAT_COLOR', 'POINT'); at.data.foreach_set("color", CH[i, j].astype(np.float32).ravel()); o = bpy.data.objects.new("WG_near", me); C.objects.link(o); print("WG_near", len(q))
'''+s[b:]
    open(p,"w",encoding="utf-8").write(s)
p="core/world.py"; s=open(p,encoding="utf-8").read()
s=s.replace('near if o.name[:4] in ("WG_a", "WG_b") else far','near if o.name.startswith("WG_near") else far')
s=s.replace('"Scale": 480.})','"Scale": 900.})').replace('n.math(\'GREATER_THAN\', r[0], .955)','n.math(\'GREATER_THAN\', r[0], .965)')
open(p,"w",encoding="utf-8").write(s)

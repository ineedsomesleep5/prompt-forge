p="core/snow.py"; s=open(p,encoding="utf-8").read()
s=s.replace("DENS = dict(near=70., mid=42., far=5.5)","DENS = dict(near=230., mid=150., far=24.)").replace("np.log(.0052), .42, n)), .0018, .0165)","np.log(.0060), .45, n)), .0020, .0200)").replace("np.minimum(size, .0075), size)","np.minimum(size, .0085), size)")
open(p,"w",encoding="utf-8").write(s)
p="core/frost.py"; s=open(p,encoding="utf-8").read()
a=s.index("    fl = None\n"); b=s.index("    sm = n.math('MULTIPLY', n.math('MAXIMUM', lay, fl)")
s=s[:a]+'''    # single flakes: ragged, unequal, in loose families, half see-through at the rim (no dots)
    fam = n.map(n.math('ADD', n.math('MULTIPLY', n.noise(pos, 19., 3), .7), n.math('MULTIPLY', mid, .5)), .50, .74, .10, 1.); fl = None
    for sc, w in ((118., .60), (270., .62)):
        dv = n.vmath('SCALE', n.vmath('SUBTRACT', n.noise(pos, sc * 1.7, 4, .75, col=True), (.5, .5, .5)), scale=2.4 / sc); v = n.node("ShaderNodeTexVoronoi", {"Vector": n.vmath('ADD', pos, dv), "Scale": sc}); q = n.sep(v.outputs["Color"]); rad = n.math('MULTIPLY', n.math('POWER', q[0], 1.8), w)
        d = n.math('MULTIPLY', n.map(n.math('SUBTRACT', rad, v.outputs["Distance"]), .0, .16, 0., .92), n.math('LESS_THAN', q[1], n.math('MULTIPLY', n.math('MULTIPLY', n.map(nz, -.15, .85), n.fmix(.8, 1., sky)), n.math('MULTIPLY', fam, n.math('MULTIPLY', gi["Snow"], 1.1))))); fl = d if fl is None else n.math('MAXIMUM', fl, d)
'''+s[b:]
if "def crystals(" not in s:
    s=s.replace("def _tri(o, dg):",'''def crystals(S, objs, n=30, size=(.0012, .0032), up=.15, near=None, r=.12, seed=1, name="FROST_crystals"):
    """MACRO: n real snow crystals (grown clumps, not a texture) lying on the upward faces and in the hollows of objs. near = (x,y,z), r: only within r metres of it.  Follows the first object. For B1, B7, B8."""
    from world import NT; from snow import _cloud_mesh, _scatter
    objs = [o for o in (objs.all_objects if hasattr(objs, "all_objects") else objs) if o.type == 'MESH' and "_snow" not in o.name]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); g = np.random.default_rng(seed); C, N, A = [], [], []
    for o in objs:
        q = _tri(o, dg)
        if not q: continue
        v, t, _ = q; a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; m = np.cross(b - a, c - a); L = np.linalg.norm(m, axis=1) + 1e-15; w = g.random((len(t), 2)); f = w.sum(1) > 1; w[f] = 1 - w[f]; ctr = a + (b - a) * w[:, :1] + (c - a) * w[:, 1:]; ok = m[:, 2] / L > up
        if near is not None: ok &= np.linalg.norm(ctr - np.array(near), axis=1) < r
        C.append(ctr[ok]); N.append((m / L[:, None])[ok]); A.append((L * np.clip(m[:, 2] / L, 0, 1) ** 1.5)[ok])
    if not C or not sum(map(len, C)): return None
    C, N, A = map(np.concatenate, (C, N, A)); fam = np.exp(2.2 * fbm(C[:, 0] / .018 + C[:, 2] / .02, C[:, 1] / .018, 77, 2)); p = A * fam; i = g.choice(len(C), min(n, len(C)), replace=False, p=p / p.sum()); s = np.exp(g.uniform(np.log(size[0]), np.log(size[1]), len(i))); P3 = C[i] + N[i] * s[:, None] * .22
    lib = S.asset("publish/WORLD_FLAKES.blend", "WF_near"); k = g.integers(0, 6, len(i)); e = np.stack([np.arctan2(-N[i][:, 1], np.maximum(N[i][:, 2], .05)) + g.normal(0, .3, len(i)), np.arctan2(N[i][:, 0], np.maximum(N[i][:, 2], .05)) + g.normal(0, .3, len(i)), g.uniform(0, 6.28, len(i))], 1)
    o = bpy.data.objects.new(name, _cloud_mesh(name, P3, s=s, k=k, e=e)); S.scene.collection.objects.link(o); md = o.modifiers.new("gn", 'NODES'); md.node_group = _scatter(name, lib); o.parent = objs[0]; o.matrix_parent_inverse = objs[0].matrix_world.inverted(); return o
def _tri(o, dg):''',1)
open(p,"w",encoding="utf-8").write(s)

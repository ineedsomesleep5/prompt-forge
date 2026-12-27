"""the dark squares: real ploughed, trampled earth (relief, clods, stones, broken straw) as instanced 10 m tiles; and crows, so that the eye gets the scale"""
import bpy, bmesh, math, numpy as np
import pn_core as C, pn_cam, pn_crow
from pn_nodes import NT, material, geogroup, add_mod, key_path
from pn_wheat import G, Soup, lib, points, stalks
def spec(rng, n, beta, lo=0.):
    """periodic fractal noise, mean 0, deviation 1"""
    k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None])*n; k[0, 0] = 1; a = k**-beta*(k > lo); a[0, 0] = 0; q = np.fft.irfft2(np.fft.rfft2(rng.normal(size=(n, n)))*a, s=(n, n)); return q/q.std()
def tile(rng, name, mat, n=256):
    x = np.linspace(-5, 5, n+1); X, Y = np.meshgrid(x, x, indexing="ij"); p = lambda a: a[np.ix_(np.arange(n+1) % n, np.arange(n+1) % n)]; lo, mid, hi = p(spec(rng, n, 1.9)), p(spec(rng, n, 1.25, 5)), p(spec(rng, n, .75, 22)); cl = p(spec(rng, n, 1.1, 14))
    tr = 1/(1+np.exp(-2.2*(p(spec(rng, n, 1.8))+.2))); fur = np.abs(np.sin(math.pi*(Y+.10*lo+.03*mid)/.78))**.8                                                   # furrows, trodden flat in places
    h = .055+.115*fur*(1-.75*tr)+.030*lo*.6+.020*mid+.0085*hi+.060*np.clip(cl-.95, 0, 1.2)**.7*(1-.5*tr); e = 5-np.maximum(np.abs(X), np.abs(Y)); k = np.clip(e/.30, 0, 1); k = k*k*(3-2*k); h = np.maximum(h, .004)*k-.03*(1-k)
    V = np.stack([X, Y, h], -1).reshape(-1, 3); i = np.arange((n+1)*(n+1)).reshape(n+1, n+1); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth(); me.materials.append(mat); return me, h
def stones(rng, name, mat, h, n=520):
    """stones and hard clods lying on the relief"""
    S = Soup(); m = h.shape[0]-1; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=.5); co = np.array([v.co for v in b.verts]); fc = np.array([[v.index for v in f.verts] for f in b.faces]); b.free()
    pos = rng.uniform(-4.7, 4.7, (n, 2)); sz = np.minimum(.022*np.exp(rng.normal(0, .75, n)), .17); z = h[((pos[:, 0]+5)/10*m).astype(int), ((pos[:, 1]+5)/10*m).astype(int)]; V = np.repeat(co[None], n, 0)
    for f, a in ((2.1, .34), (5.3, .15), (11., .06)): d = rng.normal(size=(n, 1, 3)); V = V*(1+a*np.sin((V*f+d*3).sum(-1, keepdims=True)*1.7+d[..., :1]*9)*np.cos((V[..., ::-1]*f*1.3+d*2).sum(-1, keepdims=True)))
    q = rng.uniform(0, 6.283, n); V = V*np.stack([rng.uniform(.8, 1.4, n), rng.uniform(.7, 1.1, n), rng.uniform(.45, .85, n)], -1)[:, None]*sz[:, None, None]*1.6; c, s = np.cos(q)[:, None], np.sin(q)[:, None]; V = np.stack([V[..., 0]*c-V[..., 1]*s, V[..., 0]*s+V[..., 1]*c, V[..., 2]], -1); V += np.stack([pos[:, 0], pos[:, 1], z+sz*.25], -1)[:, None]; at = np.zeros_like(V); at[..., 0] = rng.random(n)[:, None]; S.add(V, fc, at); return S.mesh(name, mat)
def stone_material(haze):
    import pn_sky; m, t, out = material("PN_stone"); r = t.sep(t.n("ShaderNodeAttribute", attribute_name="w").outputs["Vector"])[0]; p = t.n("ShaderNodeNewGeometry").outputs["Position"]; n = t.n("ShaderNodeTexNoise", {"Vector": p, "Scale": 45., "Detail": 5., "Roughness": .65}, 0)
    col = t.mix(t.m("GREATER_THAN", r, .55), t.mix(n, (.030, .018, .011, 1), (.115, .068, .038, 1), "RGBA"), t.mix(n, (.10, .090, .080, 1), (.34, .31, .27, 1), "RGBA"), "RGBA"); up = t.sep(t.n("ShaderNodeNewGeometry").outputs["Normal"])[2]; col = t.mix(t.m("MULTIPLY", pn_sky.frost(t, m.node_tree, p), t.rng(up, .0, .7)), col, (.86, .93, 1., 1), "RGBA")
    b = t.n("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": .88, "Specular IOR Level": .25, "Normal": t.n("ShaderNodeBump", {"Height": n, "Strength": .5, "Distance": .01}).outputs[0]}); t.link(haze(t, b.outputs[0]), out.inputs[0]); return m
def crows():
    """startled by the first slam; later they flee past the sun"""
    m, t, out = material("PN_crow"); b = t.n("ShaderNodeBsdfPrincipled", {"Base Color": (.011, .011, .015, 1), "Roughness": .58, "Specular IOR Level": .28}); t.link(b.outputs[0], out.inputs[0]); L = pn_crow.meshes(m)
    c = lib("PN_crows", L); rng = np.random.default_rng(21); D = {k: [] for k in ("pos", "v", "ph", "born", "life", "size")}
    def put(**kw): [D[k].append(np.asarray(v, float)) for k, v in kw.items()]
    n = 210; x, y = rng.uniform(-196, -70, n), rng.normal(0, 13, n); a = rng.normal(0, 1.0, n); s = rng.uniform(.30, .52, n); put(pos=np.stack([x, y, rng.uniform(.9, 1.4, n)], -1), v=np.stack([np.cos(a)*s, np.sin(a)*s, rng.uniform(.16, .52, n)], -1), ph=rng.uniform(0, 8, n), born=200+rng.exponential(2.6, n)+np.abs(y)*.0, life=rng.uniform(60, 90, n), size=rng.uniform(1.5, 2.0, n))
    n = 90; a = rng.normal(2.6, .5, n); s = rng.uniform(.30, .5, n); put(pos=np.stack([rng.uniform(-150, -30, n), rng.uniform(-34, 26, n), rng.uniform(13, 40, n)], -1), v=np.stack([np.cos(a)*s, np.sin(a)*s, rng.uniform(-.02, .20, n)], -1), ph=rng.uniform(0, 8, n), born=np.full(n, C.T0-6.), life=np.full(n, 90.), size=rng.uniform(1.6, 2.1, n))
    d = {k: np.concatenate(v) for k, v in D.items()}; o = points("PN_crow_points", d["pos"], v=d["v"], ph=d["ph"], born=d["born"], life=d["life"], size=d["size"]); g, t, gi, go = geogroup("PN_crow_points"); t = G(g); tm = t.key("tau", C.tau(C.FR)); ag = t.m("SUBTRACT", tm, t.attr("born")); geo = t.drop(gi.outputs[0], t.bool("OR", t.cmp("LESS_THAN", ag, 0.), t.cmp("GREATER_THAN", ag, t.attr("life"))))
    w = t.m("ADD", t.m("MULTIPLY", ag, .62), t.attr("ph")); v = t.attr("v", True); sw = t.m("MULTIPLY", t.m("SINE", t.m("ADD", t.m("MULTIPLY", ag, .11), t.attr("ph"))), 1.6); vx, vy, vz = t.sep(v); off = t.v("ADD", t.v("SCALE", v, scale=ag), t.xyz(t.m("MULTIPLY", vy, sw), t.m("MULTIPLY", vx, sw), t.m("MULTIPLY", t.m("SINE", t.m("MULTIPLY", w, math.pi/4)), -.07))); geo = t.n("GeometryNodeSetPosition", {"Geometry": geo, "Offset": off}, 0)
    rot = t.n("FunctionNodeAlignRotationToVector", {"Vector": t.xyz(vx, vy, t.m("MULTIPLY", vz, .45))}, 0, axis="X"); near = t.rng(t.cam(bpy.context.scene.camera)[3], 2.5, 6.); i = t.n("GeometryNodeInstanceOnPoints", {"Points": geo, "Instance": t.coll(c), "Pick Instance": True, "Instance Index": t.m("FLOOR", t.m("FLOORED_MODULO", w, 8.)), "Rotation": rot, "Scale": t.m("MULTIPLY", t.attr("size"), near)}, 0); g.links.new(i, go.inputs[0]); add_mod(o, g)
def build(cam, haze):
    rng = np.random.default_rng(31); gm = bpy.data.materials["PN_ground"]; wm = bpy.data.materials["PN_wheat"]; sm = stone_material(haze); T, S, W = [], [], []
    for i in range(4): me, h = tile(rng, "PN_soil_%d" % i, gm); T.append(me); S.append(stones(rng, "PN_stones_%d" % i, sm, h)); q = stalks(rng, 420, 9.4, 1, True, 1.25).mesh("PN_stub_%d" % i, wm); co = np.empty(len(q.vertices)*3, np.float32); q.vertices.foreach_get("co", co); co = co.reshape(-1, 3); m = h.shape[0]-1; ix = np.clip(((co[:, :2]+5)/10*m).astype(int), 0, m); co[:, 2] = co[:, 2]*.6+h[ix[:, 0], ix[:, 1]]; q.vertices.foreach_set("co", co.ravel()); W.append(q)
    P = np.array([(10*i+5., 10*j+5., 0.) for i in range(-31, 18) for j in range(-11, 11) if (i+j) % 2 == 0]); e, _ = C.edge(C.tau(C.FR))
    for nm, L, far in (("soil", T, 95.), ("stones", S, 48.), ("stub", W, 60.)):
        o = points("PN_%s_points" % nm, P); g, t, gi, go = geogroup("PN_%s_points" % nm); t = G(g); X, Y, D, R = t.cam(cam); py = t.sep(t.n("GeometryNodeInputPosition", out=0))[1]; out = t.bool("OR", t.cmp("LESS_THAN", t.m("ABSOLUTE", py), t.key("edge", e)), t.bool("OR", t.cmp("GREATER_THAN", R, far), t.cmp("LESS_THAN", D, -9.))); geo = t.drop(gi.outputs[0], out)
        i = t.n("GeometryNodeInstanceOnPoints", {"Points": geo, "Instance": t.coll(lib("PN_lib_"+nm, L)), "Pick Instance": True, "Instance Index": t.m("FLOOR", t.rnd(0., 3.999, 2)), "Rotation": t.n("FunctionNodeEulerToRotation", {0: t.xyz(0., 0., t.m("MULTIPLY", t.m("FLOOR", t.rnd(0., 1.999, 5)), math.pi))}, 0)}, 0); g.links.new(i, go.inputs[0]); add_mod(o, g)
    crows(); print("BUILD soil tiles, stones, crows")

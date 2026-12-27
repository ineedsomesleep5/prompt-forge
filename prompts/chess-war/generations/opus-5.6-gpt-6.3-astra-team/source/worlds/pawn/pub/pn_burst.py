"""the captures: hero shatter in extreme slow motion, then the line of bursts to the horizon. Rigid instances, flight in geometry nodes."""
import bpy, sys, math, numpy as np
import army, pawn
import pn_core as C, pn_shards as SH
from pn_nodes import NT, material, geogroup, add_mod, key_path
from pn_wheat import G, lib, points
from pn_army import scaled, hazed, rmul
GR = 9.81/900.
FIRE = [(0, (.0, .0, .0)), (.22, (.07, .005, .0)), (.48, (.42, .050, .003)), (.76, (.92, .21, .014)), (1, (2.0, .95, .16))]     # AgX turns strong red into salmon: the brighter, the yellower
def inside_material(haze):
    """break face of volcanic glass: black, wet, rippled; towards the core of the pawn it is still molten"""
    m, t, out = material("PN_break"); P = t.n("ShaderNodeAttribute", attribute_name="army_rest").outputs["Vector"]; d = t.n("ShaderNodeAttribute", attribute_name="depth").outputs["Fac"]
    n1 = t.n("ShaderNodeTexNoise", {"Vector": P, "Scale": 13., "Detail": 5., "Roughness": .62}, 0); n2 = t.n("ShaderNodeTexNoise", {"Vector": P, "Scale": 60., "Detail": 3.}, 0); v = t.n("ShaderNodeTexVoronoi", {"Vector": t.v("ADD", P, t.v("SCALE", t.n("ShaderNodeTexNoise", {"Vector": P, "Scale": 20.}, 1), scale=.03)), "Scale": 17.}, 0, feature="DISTANCE_TO_EDGE")
    q = t.m("ADD", d, t.m("MULTIPLY", t.m("SUBTRACT", n1, .5), .75)); core = t.rng(q, .04, .38); vein = t.m("MULTIPLY", t.rng(v, .035, .004), t.rng(q, .10, .40)); crust = t.m("SUBTRACT", 1., t.m("MULTIPLY", t.rng(n2, .46, .62), t.rng(v, .02, .16)))
    heat = t.m("MAXIMUM", t.m("MULTIPLY", core, t.m("ADD", .42, t.m("MULTIPLY", crust, .58))), t.m("MULTIPLY", vein, .62)); em = t.ramp(heat, FIRE)
    f = t.n("ShaderNodeLayerWeight", {"Blend": .35}, 1); col = t.mix(f, (.005, .0045, .006, 1), (.045, .032, .034, 1), "RGBA"); rr = t.v("LENGTH", t.v("SUBTRACT", P, tuple(SH.IMPACT/C.K))); rp = t.m("ADD", t.m("SINE", t.m("ADD", t.m("MULTIPLY", rr, 330.), t.m("MULTIPLY", n1, 9.))), t.m("MULTIPLY", t.m("SINE", t.m("ADD", t.m("MULTIPLY", rr, 1150.), t.m("MULTIPLY", n1, 21.))), .28)); bp = t.n("ShaderNodeBump", {"Height": t.m("ADD", t.m("ADD", t.m("MULTIPLY", n1, .35), t.m("MULTIPLY", rp, .10)), t.m("MULTIPLY", heat, -.6)), "Strength": .55, "Distance": .06})      # shell-shaped ripples run out from the point of impact, as in real volcanic glass
    b = t.n("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": t.m("ADD", .035, t.m("MULTIPLY", core, .30)), "IOR": 1.62, "Normal": bp.outputs[0], "Emission Color": em, "Emission Strength": 2.6}); t.link(haze(t, b.outputs[0]), out.inputs[0]); return m
def spark_material():
    m, t, out = material("PN_spark"); r = t.n("ShaderNodeObjectInfo").outputs["Random"]; e = t.n("ShaderNodeEmission", {0: t.ramp(r, [(0, (1., .17, .010)), (.6, (1., .34, .04)), (1, (1., .60, .18))]), 1: t.m("ADD", 1.1, t.m("MULTIPLY", t.m("POWER", r, 2.), 6.))}); t.link(e.outputs[0], out.inputs[0]); return m
def flight(c, v, floor):
    """time until a body thrown from height c with v hits the floor"""
    z = np.maximum(c[:, 2]-floor, 0); return (v[:, 2]+np.sqrt(np.maximum(v[:, 2]**2+2*GR*z, 0)))/GR
def flyers(name, coll, d, streak=False, fade=None, near=0.):
    """d: dict of arrays pos (N,3), v, ax, om, born, rel, land, size, idx"""
    o = points(name, d["pos"], v=d["v"], ax=d["ax"], om=d["om"], born=d["born"], rel=d["rel"], land=d["land"], size=d["size"], idx=d["idx"], life=d.get("life", np.full(len(d["pos"]), 1e6)))
    g, t, gi, go = geogroup(name); t = G(g); tm = t.key("tau", C.tau(C.FR)); born = t.attr("born"); ag = t.m("SUBTRACT", tm, born); geo = t.drop(gi.outputs[0], t.bool("OR", t.cmp("LESS_THAN", ag, 0.), t.cmp("GREATER_THAN", ag, t.attr("life"))))
    a = t.m("MINIMUM", t.m("MAXIMUM", t.m("SUBTRACT", ag, t.attr("rel")), 0.), t.attr("land")); v = t.attr("v", True); pop = t.v("SCALE", t.v("NORMALIZE", v), scale=t.m("MULTIPLY", t.m("MINIMUM", ag, 3.), .012))
    off = t.v("ADD", t.v("ADD", t.v("SCALE", v, scale=a), pop), t.xyz(0., 0., t.m("MULTIPLY", t.m("MULTIPLY", a, a), -GR/2)))
    # radians are read on the original points, so store them before anything moves
    geo = t.n("GeometryNodeSetPosition", {"Geometry": geo, "Offset": off}, 0); rot = t.n("FunctionNodeAxisAngleToRotation", {"Axis": t.attr("ax", True), "Angle": t.m("MULTIPLY", t.attr("om"), a)}, 0)
    if streak: rot = t.n("FunctionNodeAlignRotationToVector", {"Vector": t.v("ADD", v, t.xyz(0., 0., t.m("MULTIPLY", a, -GR)))}, 0, axis="X")
    siz = t.attr("size") if fade is None else t.m("MULTIPLY", t.attr("size"), t.key("fade", fade))
    if near: siz = t.m("MULTIPLY", siz, t.rng(t.cam(bpy.context.scene.camera)[3], near, near*3.))      # nothing small may fill the picture
    i = t.n("GeometryNodeInstanceOnPoints", {"Points": geo, "Instance": t.coll(coll), "Pick Instance": True, "Instance Index": t.attr("idx"), "Rotation": rot, "Scale": siz}, 0); g.links.new(i, go.inputs[0]); add_mod(o, g); return o
def lens(f): import pn_cam; return pn_cam.poses()(f)
def hero_flight(rng, pos, sz, rel, V, I2):
    """throw every piece: away from the blow, spread out evenly, and never between the lens and the marble pawn"""
    import pn_cam; P = pn_cam.poses(); fr = [284, 296, 308, 320, 332, 342]; cam = [(np.array(P(f)[0]), np.array(P(f)[1].to_matrix()), float(C.tau(f))) for f in fr]; wp = [np.array([float(x) for x in C.leap(t, 0)[:3]]) for _, _, t in cam]; n = len(pos); out = np.zeros((n, 3)); done = []
    for i in np.argsort(-sz):
        best, bc = None, 1e9
        for _ in range(44):
            d = unit(pos[i]-V-I2+rng.normal(0, 1.5 if sz[i] > 1.2 else 1.1, 3)); sp = (.55+1.05*rng.random())*(1.5/np.clip(sz[i], .8, 3.2))**.35*(1.25 if sz[i] < 1 else 1.); v = d*sp+unit((pos[i]-V)*np.array([1, 1, 0]))*.35+np.array([.16, .02, .24]); cost = .12*abs(sp-1.)
            for (c, R, t), w in zip(cam, wp):
                a = max(0., t-C.T0-rel[i]); q = pos[i]+v*a-np.array([0, 0, GR/2*a*a]); l = (q-c)@R; dz = -l[2]
                if q[2] < sz[i]*.3: cost += .8
                if dz < .3: continue
                h = (w+np.array([0, 0, 5.])-c)@R; hz = -h[2]; sx, sy = l[0]/dz, l[1]/dz; hx, hy = h[0]/hz, h[1]/hz; r = sz[i]*.5/dz
                if dz < hz+1 and abs(sx-hx) < 2.2/hz+r and abs(sy-hy) < 5./hz+r: cost += 3.*min(1.5, r*6)
                if abs(sx) < .6 and abs(sy) < .75: cost -= .5
                if dz < 2.2+sz[i]*.7: cost += 2.5
                if sz[i] > .9:
                    for (q2, s2) in [(e[fr_i], z2) for e, z2 in done for fr_i in [len([1 for x in cam if x[2] < t])]]:
                        g = np.linalg.norm(q-q2)-(sz[i]+s2)*.42
                        if g < .5: cost += .5*(.5-g)
            if cost < bc: best, bc = v, cost
        out[i] = best
        if sz[i] > .9: done.append(([pos[i]+best*max(0., t-C.T0-rel[i])-np.array([0, 0, GR/2*max(0., t-C.T0-rel[i])**2]) for _, _, t in cam], sz[i]))
    return out
def close_pass(pos, v, sz, ce, rel, om, f=322.):
    """aim one big piece of the head so that it hangs close beside the axis of the lens at film frame f"""
    k = np.nonzero((ce[:, 2] > 7.2) & (sz > 1.7) & (sz < 3.4))[0]
    if not len(k): k = np.argsort(-sz)[:3]
    l, q, _ = lens(f); M = np.array(q.to_matrix()); i = k[np.argmin(np.abs(sz[k]-2.4))]; to = np.array(l)+M@np.array([-2.5, -1.0, -4.6]); a = float(C.tau(f))-C.T0-rel[i]; v[i] = (to-pos[i]+np.array([0, 0, GR/2*a*a]))/a; om[i] = .10; return "%d %.1f m" % (i, sz[i])
def blobs(rng, V, I2, haze):
    """what was inside: molten glass, torn into drops and threads"""
    import bmesh; from mathutils import noise, Vector
    m, t, out = material("PN_molten"); P = t.n("ShaderNodeTexCoord").outputs["Object"]; a = t.n("ShaderNodeTexNoise", {"Vector": P, "Scale": 2.6, "Detail": 5., "Roughness": .6}, 0); f = t.n("ShaderNodeLayerWeight", {"Blend": .5}, 1); h = t.m("SUBTRACT", t.rng(a, .30, .64), t.m("MULTIPLY", f, .35)); b = t.n("ShaderNodeBsdfPrincipled", {"Base Color": (.015, .008, .006, 1), "Roughness": .12, "Emission Color": t.ramp(h, FIRE), "Emission Strength": 1.3}); t.link(b.outputs[0], out.inputs[0]); L = []
    for i in range(7):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=4, radius=.5); st = [1., 1.2, 1.6, 2.6, 3.6, 5., 1.][i]
        for q in b.verts:
            c = q.co.copy(); w = 1+.35*noise.noise(c*2.3+Vector((i*5, 0, 0)))+.12*noise.noise(c*5+Vector((i*5, 2, 0))); q.co = Vector((c.x*st, c.y*w*(1-.55*(abs(c.x)*2)**2*(st > 2)*(.6+.4*math.sin(c.x*9+i))), c.z*w*(1-.55*(abs(c.x)*2)**2*(st > 2)))); q.co.z += .22*st*math.sin(c.x*3.1+i)*(st > 2)*.5
        me = bpy.data.meshes.new("PN_blob_%d" % i); b.to_mesh(me); b.free(); me.shade_smooth(); me.materials.append(m); L.append(me)
    c = lib("PN_blobs", L); n = 150; z = rng.uniform(.8, 9.2, n); q = np.stack([rng.normal(0, .45, n), rng.normal(0, .45, n), z], -1); v = unit(q-I2+rng.normal(0, 1., (n, 3)))*(.25+1.3*rng.random(n)**1.4)[:, None]+np.array([.12, .02, .16]); w = unit(v); up = np.tile([1., 0, 0], (n, 1)); ax = unit(np.cross(up, w)); pos = q+V
    o = flyers("PN_hero_molten", c, dict(pos=pos, v=v, ax=ax, om=rng.uniform(.02, .12, n), born=np.full(n, C.T0), rel=np.linalg.norm(q-SH.IMPACT, axis=1)/7., land=flight(pos, v, .05), size=.05+.36*rng.random(n)**3.5, idx=rng.integers(0, 7, n)))
def unit(a): return a/(np.linalg.norm(a, axis=-1, keepdims=True)+1e-9)
def build(cam, haze):
    rng = np.random.default_rng(77); ins = inside_material(haze); mats = [hazed(scaled(army.obsidian(0, "rest") if False else army.obsidian(1, "rest")), haze), hazed(scaled(army.ember(1)), haze), ins]
    def body(lod): o = pawn.build("b", lod, "tmp_b"); me = o.data; bpy.data.objects.remove(o); me.transform(__import__("mathutils").Matrix.Scale(C.K, 4)); return me
    bd = body(1); hero = SH.cut("PN_hs", 0, 5, bd, mats, amp=.30, edge=.17, solid=SH.shell(bd), mixed=True); hc = lib("PN_hero_shards", [q for q, _, _ in hero]); V = np.array([5., 5., 0.]); ce = np.array([c for _, c, _ in hero]); sz = np.array([s for _, _, s in hero])
    I2 = SH.IMPACT+np.array([-1.3, -1.3, .9]); dist = np.linalg.norm(ce-SH.IMPACT, axis=1); n = len(ce); pos = ce+V; rel = dist/7.; v = hero_flight(rng, pos, sz, rel, V, I2); om = rng.uniform(.03, .13, n)*(1.9/np.clip(sz, .5, 4.5)); ax = unit(rng.normal(0, 1, (n, 3)))
    k = close_pass(pos, v, sz, ce, rel, om)                          # one big piece of the head turns right in front of the lens
    print("HERO shards: %d, bigger than 2.5 m: %d, bigger than 1 m: %d, close one: %s" % (n, (sz > 2.5).sum(), (sz > 1).sum(), k))
    flyers("PN_hero_burst", hc, dict(pos=pos, v=v, ax=ax, om=om, born=np.full(n, C.T0), rel=rel, land=flight(pos, v, .16*sz), size=np.ones(n), idx=np.arange(n)))
    blobs(rng, V, I2, haze)
    # splinters and sparks of the hero
    sp = lib("PN_splinters", [SH.splinter(rng, "PN_spl_%d" % i, [mats[0]] if i % 3 else [ins]) for i in range(12)]); m = 5200; k = rng.integers(0, n, m); q = ce[k]+rng.normal(0, .5, (m, 3)); q[:, 2] = np.clip(q[:, 2], .1, 9.6); dd = np.linalg.norm(q-SH.IMPACT, axis=1); w = rng.random(m)
    v = unit(q-I2+rng.normal(0, .9, (m, 3)))*(.35+2.5*w**1.7)[:, None]+np.array([.10, .08, .10]); siz = .035+.22*rng.random(m)**3.2; pos = q+V; flyers("PN_hero_splinters", sp, dict(pos=pos, v=v, ax=unit(rng.normal(0, 1, (m, 3))), om=rng.uniform(.05, .6, m), born=np.full(m, C.T0), rel=dd/6.5, land=flight(pos, v, .03), size=siz, idx=rng.integers(0, 12, m)))
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=.5); bmesh.ops.scale(b, vec=(6.5, .30, .30), verts=b.verts); me = bpy.data.meshes.new("PN_spark"); b.to_mesh(me); b.free(); me.materials.append(spark_material()); me.shade_smooth(); sk = lib("PN_sparks", [me])
    m = 1500; k = rng.integers(0, n, m); q = ce[k]*np.array([.6, .6, 1.])+rng.normal(0, .2, (m, 3)); v = unit(q-I2+rng.normal(0, 1.2, (m, 3)))*(.3+2.8*rng.random(m)**1.5)[:, None]+np.array([.06, .06, .16]); pos = q+V
    flyers("PN_hero_sparks", sk, dict(pos=pos, v=v, ax=unit(rng.normal(0, 1, (m, 3))), om=rng.uniform(0, .2, m), born=np.full(m, C.T0), rel=np.linalg.norm(q-SH.IMPACT, axis=1)/6.5, land=flight(pos, v, .02), size=.02+.075*rng.random(m)**2.5, idx=np.zeros(m), life=rng.uniform(12, 60, m)), streak=True, near=1.)
    # the firecracker line: every other victim, coarser pieces
    small = SH.cut("PN_ls", 70, 9, bd, mats, 0, .24, .8, solid=SH.shell(bd)); lc = lib("PN_line_shards", [q for q, _, _ in small]); ce = np.array([c for _, c, _ in small]); sz = np.array([s for _, _, s in small]); n = len(ce); D = {k: [] for k in ("pos", "v", "ax", "om", "born", "rel", "land", "size", "idx")}; E = {k: [] for k in D}; Q = {k: [] for k in (*D, "life")}
    def put(X, **kw): [X[k].append(np.asarray(x, float)) for k, x in kw.items()]
    for f in C.FILES:
        if f == 0: continue
        T = float(C.strike(f)); V = np.array([f*10+5., 5., 0.]); 
        if T > C.tau(424): continue
        ds = np.linalg.norm(ce-SH.IMPACT, axis=1); v = unit(ce-I2)*(.42+1.1*np.exp(-ds/3)+.5*rng.random(n))[:, None]+unit(ce*np.array([1, 1, 0]))*.36+np.array([.0, -.06, .55*(.5+rng.random())])+rng.normal(0, .10, (n, 3)); pos = ce+V
        put(D, pos=pos, v=v, ax=unit(rng.normal(0, 1, (n, 3))), om=rng.uniform(.04, .30, n), born=np.full(n, T), rel=ds/4.5, land=flight(pos, v, .22*sz), size=np.ones(n), idx=np.arange(n))
        m = 360 if abs(f) < 45 else 120; q = ce[rng.integers(0, n, m)]+rng.normal(0, .3, (m, 3)); q[:, 2] = np.clip(q[:, 2], .1, 9.6); v = unit(q-I2+rng.normal(0, 1.5, (m, 3)))*(.4+2.0*rng.random(m)**1.5)[:, None]+np.array([.05, .03, .35]); pos = q+V; w = rng.random(m) < .26
        put(E, pos=pos[w], v=v[w], ax=unit(rng.normal(0, 1, (int(w.sum()), 3))), om=rng.uniform(.1, .6, w.sum()), born=np.full(w.sum(), T), rel=0*pos[w][:, 0], land=flight(pos, v, .04)[w], size=.12+.40*rng.random(w.sum())**2.4, idx=rng.integers(0, 12, w.sum()))
        w = ~w; z = int(w.sum()); put(Q, pos=pos[w], v=v[w]*1.35+np.array([0, 0, .12]), ax=unit(rng.normal(0, 1, (z, 3))), om=rng.uniform(0, .2, z), born=np.full(z, T), rel=np.zeros(z), land=flight(pos, v, .02)[w], size=.07+.20*rng.random(z)**2, idx=np.zeros(z), life=rng.uniform(14, 55, z))
    import pn_cam
    def cat(X):
        d = {k: np.concatenate(x) for k, x in X.items()}; p = d["pos"]+d["v"]*d["land"][:, None]; g = np.array(pn_cam.GATE_C); k = (np.abs(p[:, :2]-g[:2]) < 8.5).all(1); return {q: x[~k] for q, x in d.items()}      # nothing comes to rest on the square that opens
    flyers("PN_line_burst", lc, cat(D)); flyers("PN_line_splinters", sp, cat(E)); flyers("PN_line_sparks", sk, cat(Q), streak=True, near=2.)
    # the light of the fire
    fr = C.FR; tt = C.tau(fr)
    def lamp(name, p, e, r, col=(1., .42, .13)):
        l = bpy.data.lights.new(name, "POINT"); l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new(name, l); o.location = p; bpy.context.scene.collection.objects.link(o); key_path(l, "energy", fr, e); return o
    a = tt-C.T0; lamp("PN_fire_hero", (5.6, 5.4, 4.6), np.where(a >= 0, 9000*np.exp(-np.clip(a, 0, 99)/14.)*np.clip(a/.7, 0, 1), 0), .8)
    l = bpy.data.lights.new("PN_kick", "AREA"); l.shape = "DISK"; l.size = 7.; l.color = (1., .60, .28); o = bpy.data.objects.new("PN_kick", l); o.location = (15., -7., 1.8); o.rotation_euler = (__import__("mathutils").Vector((15., -7., 1.8))-__import__("mathutils").Vector((3., 3., 7.))).to_track_quat("Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o); o.visible_camera = o.visible_glossy = False; key_path(l, "energy", fr, 3000*C.ss(292, 316, fr)*(1-C.ss(347, 358, fr)))      # glow of the burst on the marble while we look against the sun
    for f in list(range(-14, 0))+[1, 2]:
        a = tt-float(C.strike(f)); l_ = lamp("PN_fire_%d" % f, (f*10+5.5, 5.3, 5.), np.where(a >= 0, 52000*np.exp(-np.clip(a, 0, 99)/4.5), 0), 1.2); __import__("pn_fx").show(l_, [(int(C.film(C.strike(f))), int(C.film(C.strike(f)+26)))])

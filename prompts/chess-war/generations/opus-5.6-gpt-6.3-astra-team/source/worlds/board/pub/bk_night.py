"""the night sea of the entry (1471-1542): pictures of real volumes (pano_n.py), every one on its own relief with the true depth, handed over from lens place to lens place. The old clouds stay only where they are seen at a flat angle (horizon)"""
from bk_scene import *
import bk_nightc as NC
from bk_nightc import A, B
GAIN = dict(sun=2.7, sky=2.2, glow=1.)
def flat(n):
    """1 where the line of sight is flat (horizon), 0 where it looks down"""
    g = n("ShaderNodeNewGeometry", out=None); el = n.mul(n.m("ARCSINE", n("ShaderNodeSeparateXYZ", g.outputs["Incoming"], out=2)), -180/pi); return n.mr(n.add(el, n.mul(n.sub(n.noise(g.outputs["Position"], .05, 4., .62), .5), 12.)), -20.5, -14.)
def gated(m):
    """copy of a material that is only there at the horizon"""
    nm = m.name+"_entry"; q = bpy.data.materials.get(nm)
    if q: return q
    q = m.copy(); q.name = nm; gate_(q); return q
def gate_(q):
    nt = q.node_tree; n = N(nt); o = next(k for k in nt.nodes if k.type == "OUTPUT_MATERIAL"); src = o.inputs[0].links[0].from_socket; n.put(o.inputs[0], n("ShaderNodeMixShader", n.m("MAXIMUM", flat(n), n.sub(1., n("ShaderNodeLightPath", out=0))), n("ShaderNodeBsdfTransparent"), src))          # only the lens looks through them: light and reflections stay as they were
def split(objs):
    """old objects: untouched from B+1 on, copies with the gate before"""
    own = {}
    for o in objs:
        c = o.copy(); c.animation_data_clear(); c.name = o.name+"_entry"; coll("BD_env").objects.link(c)
        me = own.get(o.data.name)
        if me is None:                                                             # one copy of every design, shared by all its places: a material on the object would load each place on its own
            me = own[o.data.name] = o.data.copy()
            for k in range(len(me.materials)): me.materials[k] = gated(me.materials[k])
        c.data = me
        hide(c, [(1400, B)], 1468, 1802)
def med(a):
    p = np.pad(a, 1, mode="edge"); return np.median(np.stack([p[i:i+a.shape[0], j:j+a.shape[1]] for i in range(3) for j in range(3)]), 0)
def glow(n, P, z, c, al, sh, val):
    """light from below: a narrow bright core in the middle of every channel, soft dark red round it, and the flanks of the clouds beside it catch some"""
    im = bpy.data.images.get("BD_gapglow")
    if not im: G = np.load(os.path.join(NC.DIR, "gapglow.npy")); im = bpy.data.images.new("BD_gapglow", 1024, 1024, alpha=True, float_buffer=True, is_data=True); im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(G.ravel()); im.update(); im.pack()
    q = n("ShaderNodeSeparateXYZ", P, out=None).outputs; w = n.noise(P, .22, 4., .62, col=True); w = n("ShaderNodeSeparateColor", w, out=None).outputs; t = n("ShaderNodeTexImage", n("ShaderNodeCombineXYZ", n.add(n.mul(n.add(q[0], n.mul(z, .10), n.mul(n.sub(w[0], .5), 5.)), 1/820.), .5), n.add(n.mul(n.add(q[1], n.mul(z, -.06), n.mul(n.sub(w[1], .5), 5.)), 1/820.), .5)), out=None, image=im, extension="EXTEND", interpolation="Cubic"); g = n("ShaderNodeSeparateColor", t.outputs[0], out=None).outputs
    B_ = n.m("POWER", n.mx(n.m("DIVIDE", c[2], al), 0.), 1.25); fl = n.mr(n.noise(P, .12, 7., .66, .1), .35, .66, .20, 1.45); core = n.m("POWER", n.mr(n.add(n.mul(g[1], .62), n.mul(t.outputs[1], .75)), .42, 1.05), 1.6); hot = n.mul(B_, fl, core); warm = n.mul(B_, n.mr(g[1], .05, .8, .22, 1.), fl); dark = n.sub(1.12, n.m("DIVIDE", c[0], al)); spill = n.mul(n.mr(g[2], .10, .62), n.mr(z, -30., -64.), n.add(.12, n.mul(dark, 1.0))); k = n.mul(val("glow", GAIN["glow"]), al); return n.sc(n.v("ADD", n.v("ADD", n.sc((.82, .078, .0038), hot), n.sc((.115, .0060, .0005), warm)), n.sc((.085, .0065, .0009), spill)), k)
def mat(i, j, C, R, U, W, back=False):
    m, n = army._begin("KG_night_%d%s" % (i, "_back"*back)); nt = m.node_tree; tx, ty, w_, h_ = NC.tans(j); P = n("ShaderNodeTexCoord", out=3); d = n.v("SUBTRACT", P, tuple(C)); dot = lambda w: n.v("DOT_PRODUCT", d, tuple(w)).node.outputs[1]; k = n.m("DIVIDE", .5, n.mx(dot(W), 1.)); val = lambda nm, v: (lambda q: (setattr(q, "name", nm), setattr(q.outputs[0], "default_value", v), q.outputs[0])[2])(nt.nodes.new("ShaderNodeValue"))
    img = __import__("bk_duskc").small("night_%d.exr" % j); img.colorspace_settings.name = "Non-Color"; img.alpha_mode = "CHANNEL_PACKED"; im = n("ShaderNodeTexImage", n("ShaderNodeCombineXYZ", n.add(n.mul(dot(R), k, 1/tx), .5), n.add(n.mul(dot(U), k, 1/ty), .5)), out=None, image=img, extension="EXTEND", interpolation="Cubic"); c = n("ShaderNodeSeparateColor", im.outputs[0], out=None).outputs; al = n.mx(im.outputs[1], .35)
    x, y, z = n("ShaderNodeSeparateXYZ", P, out=None).outputs; u = np.array((.62, .30, .72)); u = u/u[2]; sx, sy = n.sub(x, n.mul(z, u[0])), n.sub(y, n.mul(z, u[1])); sh = n.mr(n.add(n.m("MAXIMUM", n.m("ABSOLUTE", sx), n.m("ABSOLUTE", sy)), n.mul(n.sub(n.noise(P, .07, 3., .6), .5), 9.)), 33., 50., .34, 1.)          # soft shadow of the board, far below it
    e = .95/pi; col = n.v("ADD", n.v("ADD", n.sc((.50*e, .68*e, 1.*e), n.mul(n.m("POWER", n.mx(n.m("DIVIDE", c[0], al), 0.), 1.75), al, sh, n.mr(n.add(n.mul(n.noise(P, .85, 5., .68), .7), n.mul(n.noise(P, .16, 3., .6), .3)), .32, .68, .74, 1.16), val("sun", GAIN["sun"]))), n.sc((.006, .010, .028), n.mul(c[1], val("sky", GAIN["sky"])))), glow(n, P, z, c, al, sh, val)); col = n.sc(col, n.m("DIVIDE", 1., al))
    h = n.mul(n.mr(n.mul(n("ShaderNodeCameraData", out=2), val("inv", 1.)), 95., 640., 0., .95, "LINEAR"), 1.12); el = n.mul(n.m("ARCSINE", n("ShaderNodeSeparateXYZ", n("ShaderNodeNewGeometry", out=None).outputs["Incoming"], out=2)), -180/pi); far = n.mix(n.m("MINIMUM", h, .96), col, (.044, .058, .112)); far = n.mix(n.mr(el, -40., -17., 0., .50), far, (.135, .165, .225)); em = n("ShaderNodeEmission", Color=far, Strength=1.)
    if back: army._end(n, em); return m
    t = val("gone", 0.); f = n.mr(n.sub(n.noise(P, .10, 4., .62), n.sub(1., t)), -.06, .06); f = n.m("MAXIMUM", n.mul(f, val("front", 1.)), n("ShaderNodeAttribute", attribute_name="stretch", out=2)); army._end(n, n("ShaderNodeMixShader", f, em, n("ShaderNodeBsdfTransparent"))); return m
def ROLE(f):
    """-> picture in front, picture behind it, how far the front one is gone"""
    if f > B: return -1, -1, 0.
    for i, c in enumerate(NC.CUTS):
        if abs(f-c) <= NC.OV: return i, i+1, .1+.8*(f-c+NC.OV+.5)/(2*NC.OV+1)
    i = sum(f > c for c in NC.CUTS); return i, (i+1 if f >= NC.KEYS[i][0] and i < len(NC.KEYS)-1 else i-1), 0.
def run(T, no):
    """no = the old night objects (skins)"""
    split(no); pose = NC.pose(); objs = []; ks = NC.KEYS; m = len(ks); fr = np.arange(1468, 1803); have = [i for i in range(m) if os.path.exists(os.path.join(NC.DIR, "night_%d_d.npy" % i))]; assert len(have) == m or os.environ.get("BK_SAVE") is None, "pictures of the night sea are missing"
    for i in range(m):
        j_ = min(have, key=lambda q: abs(q-i)); C, R, U, W, _ = pose(ks[j_][0]); tx, ty, w_, h_ = NC.tans(j_); im = bpy.data.images.load(os.path.join(NC.DIR, "night_%d_d.exr" % j_), check_existing=False); Wd, H = im.size; D = np.empty(Wd*H*4, np.float32); im.pixels.foreach_get(D); D = D.reshape(H, Wd, 4).astype(float); bpy.data.images.remove(im); a = D[..., 3]; X = ((np.arange(Wd)+.5)/Wd*2-1)*tx; Y = ((np.arange(H)+.5)/H*2-1)*ty; X[0], X[-1], Y[0], Y[-1] = -tx, tx, -ty, ty; X, Y = np.meshgrid(X, Y); r = X[..., None]*np.array(R)+Y[..., None]*np.array(U)+np.array(W); r = r/np.linalg.norm(r, axis=-1, keepdims=True); m_ = D[..., :3]/np.maximum(a[..., None], .05)*1000; c0 = np.array(C)+500; aa, ab, bb = c0@c0, r@c0, 1.; ma, mb = m_@c0, (m_*r).sum(-1); dt = aa*bb-ab*ab; s1, s2 = (ma*bb-mb*ab)/dt, (mb*aa-ma*ab)/dt; d = med(s2/np.maximum(s1, .5)); er = np.linalg.norm(m_-s1[..., None]*c0-s2[..., None]*r, axis=-1); ok = (a > .9) & (np.degrees(np.arcsin(r[..., 2])) < NC.TOP); d = np.where(ok, d, 0); V = np.array(C)+r*d[..., None]
        id_ = np.arange(H*Wd).reshape(H, Wd); q = np.stack([id_[:-1, :-1], id_[:-1, 1:], id_[1:, 1:], id_[1:, :-1]], -1).reshape(-1, 4); q = q[ok.ravel()[q].all(1)]; use = np.unique(q); new = np.full(H*Wd, -1); new[use] = np.arange(len(use)); V = V.reshape(-1, 3)[use]; q = new[q]; me = bpy.data.meshes.new("KG_night_%d" % i); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.astype(np.int32).ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(len(q), dtype=np.int32)*4); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(q), bool)); mt = mat(i, j_, C, R, U, W); me.materials.append(mt); o = obj("KG_night_%d" % i, me, "BD_env"); print("NIGHT %d frame %d: off the line %.3f, scale %.4f, %d faces, distance %.0f-%.0f, height %.0f..%.0f" % (i, ks[i][0], np.median(er[ok]), np.median(s1[ok]), len(q), d[ok].min(), d.max(), V[:, 2].min(), V[:, 2].max()))
        px = d*2*ty/H; g0, g1 = np.gradient(d); sl = np.hypot(g0, g1)/np.maximum(px, 1e-6); sl = np.where(ok, sl-.95*np.sqrt(np.maximum(1-r[..., 2]**2, 0))/np.maximum(-r[..., 2], .1), 0); q9 = np.pad(sl, 1, mode="edge"); sl = np.max(np.stack([q9[a_:a_+H, b_:b_+Wd] for a_ in range(3) for b_ in range(3)]), 0); me.attributes.new("stretch", "FLOAT", "POINT").data.foreach_set("value", L.sm(1.4, 3.0, sl).ravel()[use].astype(np.float32))          # where the lens place saw a wall from the side
        ob = obj("KG_night_%d_back" % i, me, "BD_env"); ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = mat(i, j_, C, R, U, W, True); role = [ROLE(int(f)) for f in fr]; fro = np.array([q_[0] == i for q_ in role]); bac = np.array([q_[1] == i for q_ in role]); gone = np.array([q_[2] if q_[0] == i else 0. for q_ in role])
        for o_, vis, s_ in ((o, fro | bac, np.where(fro, .90, 1.)), (ob, fro, np.full(len(fr), 1.12))):      # in front: the picture of the nearest place, behind it the neighbour, last the same picture without gaps. scaled round the lens: same image, clear order
            o_.visible_shadow = o_.visible_diffuse = o_.visible_transmission = o_.visible_glossy = False
            for p_ in ("hide_render", "hide_viewport"): key(o_, p_, fr, np.where(vis, 0., 1.), 0, 0)
            key(o_, "scale", fr, np.repeat(s_[:, None], 3, 1), interp=0); key(o_, "location", fr, np.array([np.array(pose(int(f))[0])*(1-k) for f, k in zip(fr, s_)]), interp=0); nt_ = (o_.material_slots[0].material if o_ is ob else mt).node_tree
            for nm, v in (("inv", 1/s_),)+((("gone", gone), ("front", fro*1.)) if o_ is o else ()):
                so = nt_.nodes[nm].outputs[0]; k0 = None
                for f, x in zip(fr, v):
                    if k0 is None or abs(x-k0) > 1e-6: so.default_value = float(x); so.keyframe_insert("default_value", frame=int(f)); k0 = x
            for c_ in gate.fcurves(nt_):
                for q_ in c_.keyframe_points: q_.interpolation = "CONSTANT"
        objs.append(o)
    return objs

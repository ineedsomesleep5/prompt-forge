"""the night sky line (1543-1712): one set of real volume clouds, pictures from the camera path (pano_d.py) on reliefs with the true depth. the towers are the towers of the day; at the turn only their light changes, then the same clouds hand over to the day picture"""
from bk_scene import *
import bk_duskc as DC, bk_night
from bk_clouds import SKY_D, SKY_N, PC
GAIN = dict(sun=1.15, sky=3.0, glow=1., pw=1.1)
def cut_old(mats):
    """from OLD+1 on the lens sees the old skins only near the board, under the soft puffs. light and reflections stay as they were"""
    for m in mats:
        nt = m.node_tree; n = N(nt); o = next(k for k in nt.nodes if k.type == "OUTPUT_MATERIAL"); src = o.inputs[0].links[0].from_socket; P = n("ShaderNodeNewGeometry", out=None).outputs["Position"]; q = n("ShaderNodeSeparateXYZ", P, out=None).outputs; r = n.m("SQRT", n.add(n.mul(q[0], q[0]), n.mul(q[1], q[1]))); v = nt.nodes.new("ShaderNodeValue"); v.name = "cut"
        f = n.mul(n.m("GREATER_THAN", n.add(r, n.mul(n.sub(n.noise(P, .05, 3., .6), .5), 40.)), DC.NEAR+12.), v.outputs[0], n("ShaderNodeLightPath", out=0)); n.put(o.inputs[0], n("ShaderNodeMixShader", f, src, n("ShaderNodeBsdfTransparent")))
        for fr, x in ((1468, 0.), (DC.OLD, 0.), (DC.OLD+1, 1.)): v.outputs[0].default_value = x; v.outputs[0].keyframe_insert("default_value", frame=fr)
        for c in gate.fcurves(nt):
            if 'nodes["cut"]' in c.data_path: [setattr(k, "interpolation", "CONSTANT") for k in c.keyframe_points]
def pic(n, name): img = DC.small(name); img.colorspace_settings.name = "Non-Color"; img.alpha_mode = "CHANNEL_PACKED"; return n("ShaderNodeTexImage", n("ShaderNodeUVMap", out=0), out=None, image=img, extension="EXTEND", interpolation="Cubic")
def mat(i, back):
    K = DC.KEYS[i]; m, n = army._begin("KG_dusk_%d%s" % (i, "_back"*back)); nt = m.node_tree; val = lambda nm, v: (lambda q: (setattr(q, "name", nm), setattr(q.outputs[0], "default_value", v), q.outputs[0])[2])(nt.nodes.new("ShaderNodeValue")); im = pic(n, "dusk_%d.exr" % i); al = n.mx(im.outputs[1], .02); c = [n.m("DIVIDE", q, al) for q in n("ShaderNodeSeparateColor", im.outputs[0], out=None).outputs[:3]]
    P = n("ShaderNodeAttribute", attribute_name="wp", out=None).outputs[1]; x, y, z = n("ShaderNodeSeparateXYZ", P, out=None).outputs; zf = n.mr(z, -10., 110., 1.12, .80); L = tuple(DC.pose()(K["f"])[0]); h0 = n.mul(n.mr(n.v("DISTANCE", P, L).node.outputs[1], 95., 640., 0., .95, "LINEAR"), zf); h1 = n.mul(n.mr(n.v("DISTANCE", P, DC.C0).node.outputs[1], 180., 780., 0., .95, "LINEAR"), zf); hz = n.m("MINIMUM", (lambda k: n.add(n.mul(h0, n.sub(1., k)), n.mul(h1, k)))(val("hzday", 0.)), .96)
    hz0 = hz; ms = n.mul(n.mr(n.add(z, n.mul(n.sub(n.noise(P, .03, 4., .6), .5), 50.)), 66., 2.), n.mr(n.m("SQRT", n.add(n.mul(x, x), n.mul(y, y))), 300., 390.), val("mist", 0.)); hz = n.add(hz, n.mul(n.sub(1., hz), ms))          # mist at the foot of the far towers
    e = .95/pi; sl_ = nt.nodes.new("ShaderNodeRGB"); sl_.name = "sunc"; sl_.outputs[0].default_value = (.50, .68, 1., 1); night = n.sc(sl_.outputs[0], n.mul(e, n.m("POWER", n.mx(c[0], 0.), GAIN["pw"]), val("sun", 0.))); sk = nt.nodes.new("ShaderNodeRGB"); sk.name = "skyc"; sk.outputs[0].default_value = (*SKY_N, 1); nt_ = val("nt", 0.); g1 = n.mx(c[1], 0.); sky = n.sc(sk.outputs[0], n.add(n.mul(n.m("POWER", g1, 1.6), nt_), n.mul(g1, n.sub(1., nt_)))); red = n.sc((.30, .024, .0015), n.mul(n.m("POWER", n.mx(c[2], 0.), 1.3), n.mr(n.noise(P, .014, 2., .5), .34, .64, .25, 1.5), val("under", 0.))); col = n.v("ADD", n.v("ADD", night, sky), red)
    if K["day"]: s_ = pic(n, "dusk_%d_s.exr" % i); d_ = n.m("DIVIDE", n("ShaderNodeSeparateColor", s_.outputs[0], out=0), n.mx(s_.outputs[1], .02)); e = 6.4/pi; col = n.v("ADD", col, n.sc((e, .61*e, .37*e), n.mul(d_, val("dsun", 0.))))
    q = n.v("DOT_PRODUCT", n("ShaderNodeNewGeometry", out=None).outputs["Incoming"], tuple(-np.array(bk_sky.sun_dir(.05)))).node.outputs[1]; hd = n.ramp(n.mr(q, -1., 1., it="LINEAR"), (0., (.30, .27, .38)), (.5, (.56, .36, .34)), (.85, (.95, .52, .28)), (1., (1.5, .85, .40))); hc = n.mix(val("hazeday", 0.), (.044, .058, .112), hd); em = n("ShaderNodeEmission", Color=n.mix(hz, col, hc), Strength=1.)
    a = n.mul(im.outputs[1], n.mr(hz0, .93, .80), n.mr(n.add(n.m("SQRT", n.add(n.mul(x, x), n.mul(y, y))), n.mul(n.sub(n.noise(P, .06, 3., .6), .5), 40.)), DC.NEAR-6., DC.NEAR+6.), val("op", 1.))          # the mist at the end of the sea melts into the sky; near the board lies the old ground under its puffs
    if i == 0: t4 = n.mul(n.mr(n.v("DISTANCE", P, (-2., 405., 40.)).node.outputs[1], 118., 100.), n.mr(z, -22., 2.), val("t4", 0.)); a = n.mul(a, n.sub(1., t4))          # the tower behind the white rook melts into the haze
    if not back: g = n.mr(n.sub(n.noise(P, .10, 4., .62), n.sub(1., val("gone", 0.))), -.06, .06); a = n.mul(a, n.sub(1., n.m("MAXIMUM", n.mul(g, val("front", 1.)), n("ShaderNodeAttribute", attribute_name="stretch", out=2))))
    army._end(n, n("ShaderNodeMixShader", a, n("ShaderNodeBsdfTransparent"), em)); return m
def warp(V):
    """the towers of the day stand a little lower than their volumes (bk_clouds.pano_mat): the same shift here"""
    d = V-np.array(PC); r = np.linalg.norm(d, axis=1); la = np.degrees(np.arcsin(d[:, 2]/r)); lo = np.arctan2(d[:, 0], d[:, 1]); l2 = np.radians(np.where(la > -4, (la-.68)/1.17, la)); return np.array(PC)+np.stack([np.cos(l2)*np.sin(lo), np.cos(l2)*np.cos(lo), np.sin(l2)], 1)*r[:, None]
def fill(d, ok, k=7):
    """the depth of a cloud goes on a little beyond its edge: the picture itself cuts the edge"""
    for _ in range(k):
        p = np.pad(np.where(ok, d, 0), 1); w = np.pad(ok.astype(float), 1); S = sum(p[1+a:p.shape[0]-1+a, 1+b:p.shape[1]-1+b] for a in (-1, 0, 1) for b in (-1, 0, 1)); Wt = sum(w[1+a:w.shape[0]-1+a, 1+b:w.shape[1]-1+b] for a in (-1, 0, 1) for b in (-1, 0, 1)); new = ~ok & (Wt > 0); d = np.where(new, S/np.maximum(Wt, 1), d); ok = ok | new
    return d, ok
def relief(i):
    K = DC.KEYS[i]; zf_ = os.path.join(DC.DIR, "dusk_%d_z.npy" % i); D = np.load(zf_ if os.path.exists(zf_) else zf_.replace("_z.", "_d.")).astype(float); H, Wd = D.shape[:2]; l, r_, lo, hi = K["box"]; C = np.array(DC.pose()(K["f"])[0]); u, v = (np.arange(Wd)+.5)/Wd, (np.arange(H)+.5)/H; u[0], u[-1], v[0], v[-1] = 0, 1, 0, 1; U, V = np.meshgrid(u, v); lon, lat = np.radians(l+(r_-l)*U), np.radians(lo+(hi-lo)*V); ray = np.stack([np.cos(lat)*np.sin(lon), np.cos(lat)*np.cos(lon), np.sin(lat)], -1)
    
    if D.shape[2] == 2: d = D[..., 0]; off = 0*d; ok = (D[..., 1] > .5) & (d > 20)
    else: d = ((D[..., :3]-C)*ray).sum(-1); off = np.linalg.norm(D[..., :3]-C-ray*d[..., None], axis=-1); ok = (D[..., 3] > .85) & (d > 20) & (off < 2.+.006*d)
    print("DUSK %d frame %d: off the line %.2f" % (i, K["f"], np.median(off[ok]))); d = np.where(ok, bk_night.med(np.where(ok, d, 0)), 0); ok &= d > 20; d, ok = fill(d, ok); Pw = C+ray*d[..., None]; R = np.hypot(Pw[..., 0], Pw[..., 1]); ok &= R > DC.NEAR-32; iv = 1/np.where(np.abs(ray) < 1e-6, 1e-6, ray); t1, t2 = (np.array((-38., -38., -14.))-C)*iv, (np.array((38., 38., -1.))-C)*iv; te, tx = np.minimum(t1, t2).max(-1), np.maximum(t1, t2).min(-1); ok &= ~((tx > np.maximum(te, 0)) & (te < d))          # not where the block that stands for the board was in the picture
    px = np.maximum(d, 1)*math.radians((hi-lo)/H); g0, g1 = np.gradient(np.where(ok, d, np.nan)); gj = np.nan_to_num(np.hypot(g0, g1)); sl = gj/px; jp = 2*gj/np.maximum(d, 20); sl = sl-.95/np.tan(np.maximum(np.abs(lat), math.radians(4.))); st = L.sm(2.5, 6., sl)*L.sm(.05, .11, jp); q9 = np.pad(st, 1, mode="edge"); st = np.max(np.stack([q9[a:a+H, b:b+Wd] for a in range(3) for b in range(3)]), 0)          # cut only where a really farther cloud lies behind: small folds stay closed, else thin lines appear
    def build(nm_, t):
        """mesh from every t-th line and column"""
        a_, b_ = (np.unique(np.r_[np.arange(0, k, t), k-1]) for k in (H, Wd)); g = np.ix_(a_, b_); h, w = len(a_), len(b_); ok_ = ok[g]
        id_ = np.arange(h*w).reshape(h, w); q = np.stack([id_[:-1, :-1], id_[:-1, 1:], id_[1:, 1:], id_[1:, :-1]], -1).reshape(-1, 4); q = q[ok_.ravel()[q].all(1)]; use = np.unique(q); new = np.full(h*w, -1); new[use] = np.arange(len(use)); W3 = Pw[g].reshape(-1, 3)[use]; q = new[q]; V3 = warp(W3) if K["set"] == "new" else W3
        me = bpy.data.meshes.new(nm_); me.vertices.add(len(V3)); me.vertices.foreach_set("co", V3.astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.astype(np.int32).ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(len(q), dtype=np.int32)*4); me.update(calc_edges=True); me.attributes.new("wp", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", W3.astype(np.float32).ravel()); me.attributes.new("stretch", "FLOAT", "POINT").data.foreach_set("value", st[g].ravel()[use].astype(np.float32)); uv = np.stack([U[g].ravel()[use], V[g].ravel()[use]], -1)[q.ravel()]; me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(np.float32).ravel())
        return me, V3, len(q)
    me, V3, nf = build("KG_dusk_%d" % i, 1); mb = me.copy(); mb.name = "KG_dusk_%d_back" % i          # as fine as the front one: with every second line the edges get teeth
    print("DUSK %d MULTI: %d faces, distance %.0f-%.0f, stretched %.1f%%" % (i, nf, d[ok].min(), d[ok].max(), 100*(st[ok] > .5).mean())); return me, mb, V3
def curve(keys): x, y = np.array(keys, float).T; return lambda f: float(np.interp(f, x, y))
def run(T, no, nm, do, dm):
    """no, nm = old night skins and their materials; do, dm = clouds of the day"""
    cut_old(nm); fr = np.arange(DC.A, DC.B+1); all_ = np.arange(1468, 1803); m = len(DC.KEYS); PO = DC.pose(); sph = do[0]; hide(sph, [(DC.END[0], 1802)], 1468, 1802)          # the day picture far away waits until both show the same
    def role(f):
        """-> picture in front, picture behind it, how far the front one is gone"""
        for i, (a, b) in enumerate(DC.CUTS):
            if a <= f <= b: return i, i+1, (f-a+1)/(b-a+2)
        i = sum(f > b for a, b in DC.CUTS); return i, (i+1 if (f >= DC.KEYS[i]["f"] or i == 0) and i < m-1 else i-1), 0.
    dfc = {}
    for q in gate.fcurves(dm[0].node_tree):                                       # light of the day picture, frame by frame
        for nm_ in ("sun", "sky", "hazeday", "skyc"):
            if '"%s"' % nm_ in q.data_path: dfc.setdefault(nm_, []).append(q)
    dv = lambda nm_, f: dfc[nm_][0].evaluate(f); up = lambda a, b, x: float(sm(a, b, x))
    sun = curve(((1543, 1.), (1684, 1.), (1694, .85), (1702, .45), (1709, 0.))); sunc = lambda f: np.array((.50, .68, 1.))*(1-up(1684, 1699, f))+np.array((1.05, .74, .52))*up(1684, 1699, f); under = curve(((1543, 1.), (1686, 1.), (1700, 0.)))          # the light on the clouds comes from the breaking edge of the eclipse, as on the board
    def sky(f): k = up(1684, 1702, f); d_ = np.array(SKY_D)*(dv("sky", f) if f >= 1702 else dv("sky", 1702)); return np.array(SKY_N)*GAIN["sky"]*(1-k)+d_*k
    def hzd(f): return dv("hazeday", f) if f >= 1702 else .5*up(1682, 1700, f)
    def dsun(f): return max(float(np.interp(f, (1697, 1703, 1712), (0., .11, dv("sun", 1712)))), 0.) if f < 1708 else float(np.interp(f, (1707, 1712), (np.interp(1707, (1703, 1712), (.11, dv("sun", 1712))), dv("sun", 1712))))
    for i in range(m):
        me, mb, V3 = relief(i); mt = mat(i, False); me.materials.append(mt); o = obj("KG_dusk_%d" % i, me, "BD_env"); mtb = mat(i, True); mb.materials.append(mtb); ob = obj("KG_dusk_%d_back" % i, mb, "BD_env"); ro = [role(int(f)) for f in fr]; fro = np.array([q[0] == i for q in ro]); bac = np.array([q[1] == i and q[0] != i for q in ro]) & (fr < DC.END[0]); gone = np.array([q[2] if q[0] == i else 0. for q in ro]); op = np.ones(len(fr))
        if i <= 1: op = np.array([up(DC.A-1, DC.OLD, f) for f in fr])          # the second one stands behind the first from the start: both fade in
        if i == m-1: op = np.array([1-up(DC.END[0], DC.END[1]+1, f) for f in fr])
        soft = i == 0
        if soft: op = op*np.where(gone > 0, 1-gone, 1.); gone = gone*0              # other places of the same heads: a plain cross fade
        bv = fro & (fr > DC.OLD) & (fr < DC.END[0]) & ~(soft & (np.array([q[2] for q in ro]) > 0))
        for o_, vis, s_ in ((o, fro | bac, np.where(fro, .94, 1.)), (ob, bv, np.full(len(fr), 1.10))):
            o_.visible_shadow = o_.visible_diffuse = o_.visible_transmission = o_.visible_glossy = False; hv = np.ones(len(all_)); hv[DC.A-1468:DC.B+1-1468] = np.where(vis, 0., 1.)
            for p_ in ("hide_render", "hide_viewport"): key(o_, p_, all_, hv, 0, 0)
            key(o_, "scale", fr, np.repeat(s_[:, None], 3, 1), interp=0); key(o_, "location", fr, np.array([np.array(PO(int(f))[0])*(1-k) for f, k in zip(fr, s_)]), interp=0); nt = o_.data.materials[0].node_tree
            tr = dict(sun=[sun(f)*GAIN["sun"] for f in fr], under=[under(f)*GAIN["glow"] for f in fr], hazeday=[hzd(f) for f in fr], hzday=[up(1552, 1600, f) for f in fr], op=op, nt=[1-up(1699, 1709, f) for f in fr], mist=[.55*up(1550, 1580, f)*(1-up(1684, 1700, f)) for f in fr], skyc=[sky(f) for f in fr], sunc=[sunc(f) for f in fr])
            if DC.KEYS[i]["day"]: tr["dsun"] = [dsun(f) for f in fr]
            if i == 0: tr["t4"] = [up(1545, 1556, f) for f in fr]
            if o_ is o: tr.update(gone=gone, front=fro*1.)
            for nm_, v in tr.items():
                so = nt.nodes[nm_].outputs[0]; k0 = None
                for f, x in zip(fr, v):
                    x = (*x, 1.) if nm_ in ("skyc", "sunc") else float(x)
                    if k0 is None or np.abs(np.array(x)-np.array(k0)).max() > 1e-6: so.default_value = x; so.keyframe_insert("default_value", frame=int(f)); k0 = x
            for c_ in gate.fcurves(nt):
                for q_ in c_.keyframe_points: q_.interpolation = "CONSTANT"
            if i >= m-2:                                                           # its relief slides along the lines of sight of the day picture onto that picture: afterwards both show the same at the same place
                d = V3-np.array(PC); r = np.linalg.norm(d, axis=1); w = L.sm(190., 250., np.hypot(V3[:, 0], V3[:, 1]))[:, None]; tg = V3*(1-w)+(np.array(PC)+d/r[:, None]*620.)*w; o_.shape_key_add(name="Basis"); sk = o_.shape_key_add(name="day"); sk.data.foreach_set("co", tg.astype(np.float32).ravel()); sk.value = 0.
                for f in range(DC.MORPH[0]-1, DC.MORPH[1]+2): sk.value = up(*DC.MORPH, f); sk.keyframe_insert("value", frame=f)

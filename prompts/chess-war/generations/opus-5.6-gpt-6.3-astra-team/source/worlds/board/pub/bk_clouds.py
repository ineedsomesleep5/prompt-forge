"""the cloud sea and the cloud towers as real volumes (shared/cloudkit.py). day = our low sun, night = the eclipse; at the turn of the day both seas have no sun, then they are swapped"""
from bk_scene import *
def hazed(m, day):
    """distance haze inside the volume: far clouds melt into the colour of the horizon"""
    nt = m.node_tree; n = N(nt); em = next(k for k in nt.nodes if k.type == "EMISSION"); src = em.inputs[0].links[0].from_socket; nt.links.remove(em.inputs[0].links[0]); inc = n("ShaderNodeNewGeometry", out=None).outputs["Incoming"]; dist = n("ShaderNodeCameraData", out=1); h = n.mul(n.mr(dist, 95., 640., 0., .95, "LINEAR"), n.mr(n("ShaderNodeSeparateXYZ", Vector=n("ShaderNodeNewGeometry", out=None).outputs["Position"], out=2), -10., 110., 1.12, .80)); h = n.m("MINIMUM", h, .96)
    q = n.v("DOT_PRODUCT", inc, tuple(-np.array(bk_sky.sun_dir(.05)))).node.outputs[1]; hz = n.ramp(n.mr(q, -1., 1., it="LINEAR"), (0., (.30, .27, .38)), (.5, (.56, .36, .34)), (.85, (.95, .52, .28)), (1., (1.5, .85, .40)))
    dv = nt.nodes.new("ShaderNodeValue"); dv.name = "hazeday"; dv.outputs[0].default_value = 1. if day else 0.; hz = n.mix(dv.outputs[0], (.044, .058, .112), hz)          # keyed: night haze turns into day haze without a jump
    n.put(em.inputs[0], n.mix(h, src, hz))
def make(T, name, day):
    import cloudkit as CK; g = np.random.default_rng(91); c = coll("BD_env"); d = bk_sky.sun_dir(math.radians(17)) if day else (.62, .30, .72); lamp = T["sky"]["sun"].data; keep = (lamp.energy, tuple(lamp.color)); out = []
    lamp.energy, lamp.color = (6.4, (1., .64, .40)) if day else (1.05, (.55, .70, 1.)); bpy.context.view_layer.update(); k = dict(sun=d, sky=(.15, .165, .26) if day else (.016, .024, .055), under=(.05, .02, .02) if day else (.10, .012, .001), collection=c)
    out.append(CK.sea(name+"_sea", z=-19., radius=520., seed=1, tile=290., **k))
    for q in out[0].children: q.scale.x *= 641/640; q.scale.y *= 641/640          # one voxel of overlap closes the seams between the tiles
    for i in range(9): a = pi*(.02+.96*i/8)+g.normal(0, .05); r = g.uniform(300, 520); out.append(CK.tower(name+"_t%d" % i, loc=(r*cos(a), r*sin(a), -42), size=r*g.uniform(.24, .44), seed=i+1, rot=0., **k))
    lamp.energy, lamp.color = keep; mats = {}
    for o in out: m = bpy.data.materials[o["cloudkit_mat"]] if "cloudkit_mat" in o else o.material_slots[0].material; mats[m.name] = m; m.name = m.name if m.name.startswith("BD_") else "BD_"+m.name
    for m in mats.values(): hazed(m, day)
    objs = [q for o in out for q in ([o]+list(o.children))]
    for q in objs:
        if q.type == "VOLUME": q.visible_shadow = q.visible_diffuse = q.visible_glossy = q.visible_transmission = False          # seen by the lens only: marble mirrors the photo sky, and no light ray has to march
    return objs, list(mats.values())
def xyz_(n, v): return n("ShaderNodeSeparateXYZ", Vector=v, out=None).outputs
def skin_mat(name, day, sd, se, sc, sky, under, soft=True):
    """scattered light of the volume, stored on the skin of the cloud (ck_mesh.py): costs no more than a wall. torn, see-through edges"""
    m, n = army._begin(name)
    if n is None: return m
    val = lambda nm, v: (lambda k: (setattr(k, "name", nm), setattr(k.outputs[0], "default_value", v), k.outputs[0])[2])(m.node_tree.nodes.new("ShaderNodeValue")); at = lambda k: n("ShaderNodeAttribute", attribute_name=k, out=2); geo = n("ShaderNodeNewGeometry", out=None); P = geo.outputs["Position"]; c = n.v("DOT_PRODUCT", geo.outputs["Incoming"], tuple(-np.array(sd, float)/np.linalg.norm(sd))).node.outputs[1]
    hg = lambda k: n.mul(n.m("POWER", n.mx(n.add(n.mul(c, -2*k), 1+k*k), .02), -1.5), 1-k*k); ph = n.m("MINIMUM", n.add(n.mul(hg(.72), .5), n.mul(hg(-.12), .5)), 2.4); a = n.noise(P, .30, 4., .62); b = n.noise(P, 1.3, 2., .65); e = se/pi; u = np.array(sd, float)/np.linalg.norm(sd); ao = at("l_ao"); pit = n.mul(n.mr(n.add(n.mul(a, .75), n.mul(b, .25)), .30, .68, .94, 1.04), n.mr(ao, .0, 1., .46, 1.14))
    q = n.v("ADD", P, n.sc(tuple(u/u[2]), n.mul(xyz_(n, P)[2], -1.))); q = xyz_(n, q); sh = n.mr(n.m("MAXIMUM", n.m("ABSOLUTE", q[0]), n.m("ABSOLUTE", q[1])), 37.5, 45., .10, 1.)      # the shadow of the board on the clouds
    sun = n.sc(tuple(k*e for k in sc), n.mul(n.add(n.mul(sh, n.sub(1., geo.outputs["Backfacing"]), n.add(.07, n.mul(n.mr(at("l_big"), .12, 1.), 1.28)), n.add(n.mul(at("l_sun"), ph, .52), n.mul(at("l_ms"), .74))), n.mul(geo.outputs["Backfacing"], .42)), val("sun", 1.), pit)); sc_ = m.node_tree.nodes.new("ShaderNodeRGB"); sc_.name = "skyc"; sc_.outputs[0].default_value = (*sky, 1); sk = n.sc(sc_.outputs[0], n.mul(at("l_sky"), val("sky", 1.), pit)); lo = n.sc(under, n.mul(at("l_low"), val("under", 1.))) if day else n.sc(under, n.mul(n.add(.12, n.m("POWER", n.mr(ao, .98, .10, 0., 1., "LINEAR"), 1.25)), n.mr(xyz_(n, P)[2], -10., -40., .02, 1.), n.mr(n.noise(P, .014, 2., .5), .34, .64, .25, 1.5), val("under", 1.))); em = n("ShaderNodeEmission", Color=n.v("ADD", n.v("ADD", sun, sk), lo), Strength=n.mr(n.v("LENGTH", n.v("MULTIPLY", P, (1., 1., 0.))).node.outputs[1], 120., 250., .80, 1.), out=0)          # under the puffs the skin is a little darker than they are
    if not soft:                                                                   # below the front edge of the board only the soft puffs stay, no skin sticks out of them
        x_, y_, z_ = xyz_(n, P); cut = n.mul(n.m("LESS_THAN", n.m("ABSOLUTE", x_), 62.), n.m("LESS_THAN", y_, -39.), n.m("GREATER_THAN", y_, -84.), n.m("GREATER_THAN", n.add(z_, n.mul(n.sub(a, .5), 9.)), -16.5)); army._end(n, n("ShaderNodeMixShader", cut, em, n("ShaderNodeBsdfTransparent"))); return m
    f = n("ShaderNodeLayerWeight", Blend=.5, out=1); al = n.mr(n.add(f, n.mul(n.sub(n.add(n.mul(a, .5), n.mul(b, .5)), .5), .75)), .97, .42); army._end(n, n("ShaderNodeMixShader", al, n("ShaderNodeBsdfTransparent"), em)); return m
def skin(shape, tag, mat):
    nm = "BD_skin_%s_%s" % (shape, tag); me = bpy.data.meshes.get(nm)
    if me: return me
    d = np.load(os.path.join(r"{{FOLDER}}\worlds\board\cache\cm", "%s_%s.npz" % (shape, tag))); P, F = d["P"], d["T"]; me = bpy.data.meshes.new(nm); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32)*3); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    for k in ("l_sun", "l_ms", "l_sky", "l_low", "l_ao", "l_big"): me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", d[k] if k in d else d["l_sun"])
    me.materials.append(mat); return me
def make_skin(T, name, day):
    g = np.random.default_rng(91); tag = "day" if day else "night"; sd = bk_sky.sun_dir(math.radians(17)) if day else (.62, .30, .72); m = skin_mat(name+"_skin", day, sd, *(q_ := (5.3, (1., .61, .37), SKY_D, (.05, .02, .02)) if day else (.95, (.50, .68, 1.), SKY_N, (.30, .022, .0014)))); hazed(m, day); m2 = skin_mat(name+"_skinfar", day, sd, *q_, soft=False); hazed(m2, day); objs = []; tile = 290.; k = 3
    for i in range(-k, k+1):
        for j in range(-k, k+1):
            x, y = i*tile+107., j*tile+177.
            if math.hypot(max(0, abs(x)-tile/2), max(0, abs(y)-tile/2)) < 560: objs.append(obj("%s_sea_%d_%d" % (name, i, j), skin("sea", tag, m2), "BD_env", (x, y, -19-tile*.105), tile))
    for i in range(-k, k+1):                                                         # a second floor under the first: no hole looks into the void
        for j in range(-k, k+1):
            x, y = i*tile+107.+tile*.46, j*tile+177.+tile*.31
            if math.hypot(max(0, abs(x)-tile/2), max(0, abs(y)-tile/2)) < 330: objs.append(obj("%s_low_%d_%d" % (name, i, j), skin("sea", tag, m2), "BD_env", (x, y, -64-tile*.105), tile))
    h = np.random.default_rng(92)
    for i in range(58):                                                            # heads of every size grow out of the sea: no rows
        a, r = h.uniform(0, 2*pi), h.uniform(190, 520); s_ = h.uniform(26, 58)*(.7+r/420); objs.append(obj(name+"_h%d" % i, skin(("tower_a", "tower_b", "bank")[i % 3], tag, m), "BD_env", (r*cos(a), r*sin(a), min(-26-s_*h.uniform(.25, .55), -24-s_*(.9 if r < 150 else .3))), s_*(1.7 if i % 3 == 2 else 1.)))
    for i in range(9): a = pi*(.02+.96*i/8)+g.normal(0, .05); r = g.uniform(300, 520); objs.append(obj(name+"_t%d" % i, skin("tower_a" if i % 2 == 0 else "tower_b", tag, m), "BD_env", (r*cos(a), r*sin(a), -42), r*g.uniform(.24, .44)))
    for o in objs: o.visible_shadow = o.visible_diffuse = o.visible_transmission = False
    return objs, [m, m2]
SKY_D, SKY_N = (.090, .120, .245), (.006, .010, .028)
PC = (2.4, -66., 34.5); PCACHE = r"{{FOLDER}}\worlds\board\cache"              # lens place and height range of the panorama (pano.py)
def pano_mat(name, near, T=None):
    """the volumes as they look from the lens place of frame 1 (pano.py: R sun, G sky, B haze, A alpha), lit by the same keyed values as the skins. near = projected onto the sea round the board"""
    m, n = army._begin(name)
    if n is None: return m
    nt = m.node_tree; val = lambda nm, v: (lambda k: (setattr(k, "name", nm), setattr(k.outputs[0], "default_value", v), k.outputs[0])[2])(nt.nodes.new("ShaderNodeValue")); geo = n("ShaderNodeNewGeometry", out=None); P = geo.outputs["Position"]; d = xyz_(n, n.v("NORMALIZE", n.v("SUBTRACT", P, PC)))
    lon, lat = n.mul(n.m("ARCTAN2", d[0], d[1]), 180/pi), n.mul(n.m("ARCSINE", d[2]), 180/pi); lat = lat if near else n.add(lat, n.mul(n.mx(n.add(lat, 4.), 0.), .17))          # the towers a little lower: their tops stay in the picture of frame 1
    def pic(f, lo, hi, le, ri):
        img = bpy.data.images.load(os.path.join(PCACHE, f), check_existing=True); img.colorspace_settings.name = "Non-Color"; img.alpha_mode = "CHANNEL_PACKED"; im = n("ShaderNodeTexImage", n("ShaderNodeCombineXYZ", n.mul(n.sub(lon, le), 1/(ri-le)), n.m("MINIMUM", n.mx(n.mul(n.sub(lat, lo), 1/(hi-lo)), .0005), .9995)), out=None, image=img, extension="REPEAT", interpolation="Linear"); return im.outputs[0], im.outputs[1]
    if os.path.exists(os.path.join(PCACHE, "pano_big.exr")):                        # the whole round, and the horizon in front of the lens of frame 1 once more, finer
        (ca, aa), (cb, ab) = pic("pano_big.exr", -66., 24., -180., 180.), pic("pano_fine.exr", -22., 24., -40., 40.); k = n.mul(n.mr(n.m("ABSOLUTE", lon), 39.5, 36.), n.mr(lat, -21.5, -18.)); cc = n.mix(k, ca, cb); al = n.add(n.mul(aa, n.sub(1., k)), n.mul(ab, k))
    else: cc, al = pic("pano.exr", -66., 46., -180., 180.)
    if near and os.path.exists(os.path.join(PCACHE, "pano_down.exr")):              # under the lens: the picture that looks straight down
        img = bpy.data.images.load(os.path.join(PCACHE, "pano_down.exr"), check_existing=True); img.colorspace_settings.name = "Non-Color"; img.alpha_mode = "CHANNEL_PACKED"; w_ = n.m("DIVIDE", .5/math.tan(math.radians(42.)), n.mx(n.mul(d[2], -1.), .2)); im = n("ShaderNodeTexImage", n("ShaderNodeCombineXYZ", n.add(n.mul(d[0], w_), .5), n.add(n.mul(d[1], w_), .5)), out=None, image=img, extension="EXTEND", interpolation="Linear"); k = n.mr(lat, -53., -58.); cc = n.mix(k, cc, im.outputs[0]); al = n.add(n.mul(al, n.sub(1., k)), n.mul(im.outputs[1], k))
    al = n.mul(al, n.mr(lat, 23.9, 23.)) if os.path.exists(os.path.join(PCACHE, "pano_big.exr")) else al; c = n("ShaderNodeSeparateColor", cc, out=None).outputs; e = 6.4/pi; sun = n.mul(c[0], val("sun", 1.)); x_, y_, z_ = xyz_(n, P)
    sc_ = nt.nodes.new("ShaderNodeRGB"); sc_.name = "skyc"; sc_.outputs[0].default_value = (*SKY_D, 1); q = n.v("DOT_PRODUCT", geo.outputs["Incoming"], tuple(-np.array(bk_sky.sun_dir(.05)))).node.outputs[1]; hz = n.ramp(n.mr(q, -1., 1., it="LINEAR"), (0., (.30, .27, .38)), (.5, (.56, .36, .34)), (.85, (.95, .52, .28)), (1., (1.5, .85, .40))); hz = n.mix(val("hazeday", 1.), (.044, .058, .112), hz)
    if not near:                                                                   # the mist under the far end of the sea melts into the sky: no line at the horizon
        k_ = n.mr(n.m("DIVIDE", c[2], n.mx(al, .05)), .93, .80); al = n.mul(al, k_); c = [n.mul(c[i], k_) for i in range(3)]; sun = n.mul(c[0], nt.nodes["sun"].outputs[0])
    if near:                                                                       # shadow of the board on the clouds under it
        w = np.array(bk_sky.sun_dir(math.radians(17))); w = w/w[2]; s_ = xyz_(n, n.v("ADD", P, n.sc(tuple(w), n.mul(z_, -1.)))); sun = n.mul(sun, n.mr(n.m("MAXIMUM", n.m("ABSOLUTE", s_[0]), n.m("ABSOLUTE", s_[1])), 37.5, 47., .16, 1.))
    col = n.v("ADD", n.v("ADD", n.sc((e, .61*e, .37*e), sun), n.sc(sc_.outputs[0], n.mul(c[1], val("sky", 1.)))), n.sc(hz, c[2]))
    if near:
        em = n("ShaderNodeEmission", Color=n.sc(col, n.m("DIVIDE", 1., n.mx(al, .35))), Strength=1.); a = n.noise(P, .05, 3., .6); far = n.m("GREATER_THAN", n.add(n.m("SQRT", n.add(n.mul(x_, x_), n.mul(y_, y_))), n.mul(n.sub(a, .5), 90.)), 215.)
        if near != "floor": far = n.m("MAXIMUM", far, n.m("LESS_THAN", n.add(y_, n.mul(n.sub(n.noise(P, .16, 3., .6), .5), 14.)), -48.))          # in front of the board no skin: a quiet floor under the soft puffs carries the picture
        import bk_near
        if bk_near.ON: far = n.m("MAXIMUM", far, bk_near.mask(T, n, nt, lat, P))          # it opens onto the deep sea under the lens
        army._end(n, n("ShaderNodeMixShader", far, em, n("ShaderNodeBsdfTransparent")))
    else: tr = n("ShaderNodeBsdfTransparent", Color=n("ShaderNodeCombineXYZ", *(n.sub(1., al),)*3)); army._end(n, n("ShaderNodeAddShader", n("ShaderNodeEmission", Color=col, Strength=1.), tr))
    return m
def make_pano(T, name, day):
    """far: a sphere that carries the panorama. near: the skin of the sea carries the same picture, so the lens can move"""
    import bmesh; b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=96, v_segments=64, radius=620.); me = bpy.data.meshes.new(name+"_sphere"); b.to_mesh(me); b.free(); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); far, near = pano_mat(name+"_panofar", False), pano_mat(name+"_panonear", True, T); me.materials.append(far); objs = [obj(name+"_sphere", me, "BD_env", PC)]; tile = 290.
    sk = skin("sea", "day", near); sk.materials.clear(); sk.materials.append(near)
    for i in range(-2, 3):
        for j in range(-2, 3):
            x, y = i*tile+107., j*tile+177.
            if math.hypot(max(0, abs(x)-tile/2), max(0, abs(y)-tile/2)) < 235: objs.append(obj("%s_sea_%d_%d" % (name, i, j), sk, "BD_env", (x, y, -19-tile*.105-.25), tile))
    fl = pano_mat(name+"_panofloor", "floor", T); me = bpy.data.meshes.new(name+"_floor"); gx, gy = np.linspace(-260, 260, 27), np.linspace(-260, -36, 13); V = [(x, y, -25.-.05*max(0, -50-y)) for y in gy for x in gx]; me.from_pydata(V, [], [(j*27+i, j*27+i+1, j*27+i+28, j*27+i+27) for j in range(12) for i in range(26)]); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.materials.append(fl); objs.append(obj(name+"_floor", me, "BD_env"))
    for o in objs: o.visible_shadow = o.visible_diffuse = o.visible_transmission = False
    ms = [far, near, fl]; import bk_near
    if bk_near.ON: do_, dm_ = bk_near.deep(T, name); objs.append(do_); ms.append(dm_)      # the deep sea
    return objs, ms
def tint(mats, keys):
    for m in mats:
        o = m.node_tree.nodes["skyc"].outputs[0]
        for f, c in keys: o.default_value = (*c, 1); o.keyframe_insert("default_value", frame=f)
def fade(mats, what, keys, absolute=None):
    if absolute:
        for m in mats:
            o = m.node_tree.nodes[what].outputs[0]
            for f, v in absolute: o.default_value = v; o.keyframe_insert("default_value", frame=f)
        return
    for m in mats:
        o = m.node_tree.nodes[what].outputs[0]; b = o.default_value
        for f, v in keys: o.default_value = b*v; o.keyframe_insert("default_value", frame=f)
NIGHT = os.environ.get("BK_NIGHT", "1") == "1"
def volumes(T, swap=None):
    """swap = frame where night turns into day (world king)"""
    global make
    if os.environ.get("BK_CLOUDS", "pano") in ("skin", "pano"): make = make_skin
    else: T["s"]["cw_volume"] = os.environ.get("BK_VOL", "0,256,1,1")
    do, dm = (make_pano if os.environ.get("BK_CLOUDS", "pano") == "pano" else make)(T, "BD_cv", True)
    if swap:
        q = swap-4; no, nm = make(T, "BD_cn", False); fade(nm, "sun", ((q-14, 1.), (q, 0.))); fade(dm, "sun", ((swap, 0.), (swap+34, .62), (1775, 1.))); tint(nm, ((q-16, SKY_N), (q, tuple(.36*k for k in SKY_D)))); fade(nm, "under", ((q-16, 1.), (q, .0))); fade(nm, "hazeday", None, ((q-18, 0.), (q, .5))); fade(dm, "hazeday", None, ((swap, .5), (swap+36, 1.))); fade(dm, "sky", ((swap, .36), (1775, 1.)))
        for m in nm:                                                               # the clouds of the night dissolve in front of the clouds of the day
            nt = m.node_tree; n = N(nt); o_ = next(k for k in nt.nodes if k.type == "OUTPUT_MATERIAL"); src = o_.inputs[0].links[0].from_socket; v = nt.nodes.new("ShaderNodeValue"); v.name = "gone"; n.put(o_.inputs[0], n("ShaderNodeMixShader", v.outputs[0], src, n("ShaderNodeBsdfTransparent")))
            for f, k in ((swap-7, 0.), (swap+9, 1.)): v.outputs[0].default_value = k; v.outputs[0].keyframe_insert("default_value", frame=f)
        for o in no: hide(o, [(1400, swap+8)] if not NIGHT else [(1543, swap+8)], 1468, 1802)
        if NIGHT: import bk_night; bk_night.run(T, no)          # the entry has its own sea, rendered from above
        for o in do: hide(o, [(swap-7, 1802)], 1468, 1802)
        if NIGHT and os.environ.get("BK_DUSK", "1") == "1": import bk_dusk; bk_dusk.run(T, no, nm, do, dm)          # 1543-1712: real volumes for the far towers and the horizon

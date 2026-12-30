"""B at full draw. pose + build.  tools/q.py cpu -- --python work/ARCHER/bdraw.py -- [--parts KABUTO,MASK..] [--views] [--publish]"""
import sys; sys.path.insert(0, 'core'); sys.path.insert(0, 'work/ARCHER'); from common import *
import samurai, numpy as np
A = args(); opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
BOW = dict(np.load(P('work/ARCHER/bow.npz'))); NB = int(BOW['NB']); iN = int(BOW['iN']); iG = int(BOW['iG']); L_ARROW = float(BOW['L_ARROW'])
BOW_Y = .019; CANT = math.radians(0)        # the stave stands left of the arrow; cant about the arrow axis
PX, PY, PZ = -.030, .165, .018      # he stands on trodden snow: the mask clears the shaft (his feet are never in the picture)
import path, json
def nock(f): x, y, z = BOW['pos'][int(f)][NB + iN][0], 0., 1.5; return Vector((x, y, z))
HZ = float(opt('--hz', -52))
GRASP = json.load(open(P('work/ARCHER/hands/grasp.json')))
samurai.grip = lambda: {k: dict(p=GRASP[k]['wrist'], d=GRASP[k]['fdir']) for k in ('R', 'L')}      # the archer's own hands
T97 = path.tw(97); tau = lambda f: max(0., path.tw(f) - T97)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., (x - a) / (b - a))))
def nz3(t): return .6 * math.sin(t * 57.) + .4 * math.sin(t * 91. + 1.3)      # muscle tremble, about 9-14 Hz
def bowp(f):
    if f <= 97: i = int(max(1, f)); j = min(97, i + 1); w = max(0., f - i); return BOW['pos'][i] * (1 - w) + BOW['pos'][j] * w
    k = min(len(BOW['sub']) - 1, (f - 97) / .125); i = int(k); j = min(len(BOW['sub']) - 1, i + 1); w = k - i; return BOW['sub'][i] * (1 - w) + BOW['sub'][j] * w
def hold_L(f=97):
    p = bowp(f); t = tau(f); g0 = bowp(97)[iG]; q = p[iG]; z = Vector((.17, 0, .985)).normalized(); g = Vector((g0[0], BOW_Y, 1.452))
    k = .016 * (1 - math.exp(-(t / .018) ** 2)) ; g += Vector((k, .010 * ss(.004, .05, t), -.012 * ss(.008, .06, t)))      # the arm that pushed 35 kg goes on a little
    g += Vector((.0004, .0003, .0007)) * nz3(path.tw(f)) * ss(20, 97, f) * (1 - ss(.0, .02, t)); M = samurai.sword_matrix((0, 0, 0), z, Vector((z.z, 0, -z.x)))
    return Matrix.Translation(-Vector((PX, PY, PZ))) @ Matrix.Translation(g) @ M @ Matrix.Translation((0, 0, .20))
def hold_R(f=97):
    p = bowp(min(f, 97)); n = Vector((p[NB + iN][0], 0., 1.5 - .0145)); z = Vector((-.20, 0, .98)).normalized(); e = Vector((z.z, 0, -z.x)); M = samurai.sword_matrix((0, 0, 0), z, e); t = tau(f)
    n += Vector((.0002, .0003, .0004)) * nz3(path.tw(f) + 3) * ss(20, 97, f)
    if t > 0:       # 35 kg gone: the hand shoots back along the arrow line, out and up a little, and turns open
        k = 1 - math.exp(-(t / .030) ** 1.7); n += Vector((-.205 * k, -.045 * k ** 1.5, .022 * k)); M = Matrix.Rotation(math.radians(20 * k), 4, 'X') @ Matrix.Rotation(math.radians(HZ * k), 4, 'Z') @ Matrix.Rotation(math.radians(10 * k), 4, 'Y') @ M
    return Matrix.Translation(-Vector((PX, PY, PZ))) @ Matrix.Translation(n) @ M
JO = float(opt('--jolt', 1.)); HC = [float(x) for x in opt('--hc', '0,0').split(',')]
def pose(f=97):
    t = tau(f); w = path.tw(f); d = ss(1, 97, f); k = 1 - math.exp(-(t / .035) ** 1.7); br = math.sin(min(1., max(0., (f - 4) / 74)) * math.pi)      # br: the long breath out
    sh = math.sin(t * 2 * math.pi * 11) * math.exp(-t / .05) if t > 0 else 0.
    jo = math.sin(t * 2 * math.pi * 19) * math.exp(-t / .045) * JO if t > 0 else 0.      # 35 kg gone: the chest springs open and back (peak f109, back f118)
    return dict(place=(PX, PY, -90, PZ), pelvis=(0, .0, .902 + float(opt('--up', 0.))), pelvis_r=(0, 0, 0), spine=(-3 + 1. * k, -2 + .5 * br, 0), chest=(-12.5 - 1.5 * d - 3.5 * k - 2.2 * jo, -1.2 * br + .8 * d - 1.4 * jo, .8 * sh + 2.4 * jo), head=(82 + .5 * k + HC[0] * jo, 3 - .5 * d + .6 * sh + HC[1] * jo, 3 + float(opt('--chin', 0))), neck_to=(.02, -.046, float(opt('--neck', .012))), lame_roll=16,
      footL=(.02, .32, 38, 0), footR=(-.02, -.27, -34, 0), kneeL=(1, .45, 0), kneeR=(1, -.45, 0), sheathed=True, saya=samurai.SAYA, hands="grip", holdL=hold_L(f), holdR=hold_R(f), elbowL=(.1, .2, -1), elbowR=(-1. + .75 * k, -.4 - .6 * k, .35 - .1 * k), clav=26 + 1.5 * sh + 4.5 * jo)
_solve0 = samurai.solve
def solve(p, report=None):
    D = _solve0(p, report)
    if p.get("neck_to"):        # bend the neck: the head pivot moves by neck_to (rest axes = world), neck bone turns after it
        h, t, _ = samurai.J["neck"]; a = D["neck"] @ h; b = D["neck"] @ t; q = (b - a).rotation_difference(b + Vector(p["neck_to"]) - a); D["neck"] = Matrix.Translation(a) @ q.to_matrix().to_4x4() @ Matrix.Translation(-a) @ D["neck"]
        D["head"] = Matrix.Translation(D["neck"] @ t - b) @ D["head"]
    return D
samurai.solve = solve
_settle0 = samurai.settle
def settle(c, rig, pn=None):
    _settle0(c, rig, pn); r = POSE_.get("lame_roll", 0); lm = sorted([o for o in c.objects if o.get("part") == "KABUTO" and "_lame" in o.name], key=lambda o: o.name)
    for i, o in enumerate(lm): pv = Vector((.10, .03, o["pivot"][2])); o.matrix_basis = Matrix.Translation(pv) @ Matrix.Rotation(math.radians(r * (i + 1) / len(lm)), 4, 'Y') @ Matrix.Translation(-pv) @ o.matrix_basis      # the drawing arm pushes the neck guard up on the right
samurai.settle = settle
_take0 = samurai.take
def take(f, cn, part, c, bone=None):
    if part == 'HANDS': f = P('publish', 'HANDS_DRAW.blend')
    _take0(f, cn, part, c, bone)
samurai.take = take
def hair(c, rig):
    """mane and beard, until the DRAW mane is simulated: the STANCE one, bound to the head"""
    fn = 'HAIR_DRAW' if os.path.exists(P('publish', 'HAIR_DRAW.blend')) else 'HAIR'; cn = 'HAIR_B_DRAW' if fn == 'HAIR_DRAW' else 'HAIR_B_STANCE'; old = set(c.objects); _take0(P('publish', fn + '.blend'), cn, 'HAIR', c, None)
    for o in set(c.objects) - old:
        if '_drops' in o.name: bpy.data.objects.remove(o); continue
        o.data = o.data.copy(); samurai.attach(o, rig)
        if '_mane' in o.name and '--noanim' not in A:
            sys.path.insert(0, P('work', 'ARCHER', 'hair')); import hairlib as H
            for f in range(0, 173): H.set_time(o, min(1., path.tw(f) / 1.04), frame=f); H.set_time(o, 1 - math.exp(-(tau(f) / .030) ** 1.7), frame=f, name='Kick')
def keyed(ob, path_, vals, frames):
    for f, v in zip(frames, vals): setattr(ob, path_, v); ob.keyframe_insert(path_, frame=f)
def sode(c, rig, F):
    """shoulder guards: a tiny breathing sway, then the shock of the release: they swing out and back on their cords, the lames fan"""
    for o in c.all_objects:
        if '_sodecords.' in o.name:
            for m in o.modifiers:
                if m.type == 'HOOK': m.object = next((x for x in c.all_objects if '_sode.' in x.name and x.name.split('_sode.')[1][0] == o.name.split('_sodecords.')[1][0]), None); m.matrix_inverse = Matrix.Identity(4)
    for o in [o for o in c.all_objects if '_sode.' in o.name and o.type == 'MESH' and o.get('pivot') is not None and '_snow' not in o.name]:
        sd = o.name.split('_sode.')[1][0]; pb = rig.pose.bones['clav.' + sd]; Q = (rig.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted()).to_3x3().normalized(); pv = Vector(o['pivot']); base = o.matrix_basis.copy(); o.rotation_mode = 'QUATERNION'; low = Q.transposed() @ Vector((float(opt('--sodex', .015)), 0, -float(opt('--sodez', .032)))) if sd == 'L' else Vector()      # his left guard lies lower on the arm: the mouth of the mask stays free
        out = Q @ Vector((1. if sd == 'L' else -1., 0, .35)); out.z = 0; out.normalize(); hinge = out.cross(Vector((0, 0, -1))); front = Vector((0, -1, 0)); ks = o.data.shape_keys.key_blocks if o.data.shape_keys else {}; prev = None
        g = (1.0, -1.) if sd == 'L' else (1.45, 1.); lat = out
        for f in F:
            w, t = path.tw(f), max(0., tau(f) - (.003 if sd == 'R' else .007)); a = math.sin(2 * math.pi * .9 * w + (1.3 if sd == 'L' else 2.9)); d = math.exp(-t / .16)
            fl = .02 + .008 * a + g[0] * .21 * math.sin(2 * math.pi * 4.1 * t) * d; fo = .012 * a + g[1] * .10 * math.sin(2 * math.pi * 5.3 * t) * d
            rt = max(0., t); fl += g[0] * .055 * math.sin(2 * math.pi * 27 * rt) * math.exp(-rt / .035); fo += .040 * math.sin(2 * math.pi * 34 * rt + .4) * math.exp(-rt / .030) * (rt > 0)      # the plates rattle
            Rw = Matrix.Rotation(-fl, 3, hinge) @ Matrix.Rotation(fo, 3, lat); R = (Q.transposed() @ Rw @ Q).to_4x4(); o.matrix_basis = Matrix.Translation(pv + low) @ R @ Matrix.Translation(-pv) @ base; q = o.rotation_quaternion.copy()
            if prev and prev.dot(q) < 0: o.rotation_quaternion = -q
            prev = o.rotation_quaternion.copy(); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
            t2 = max(0., t - .006)
            for nm, v in (('bend_fore', .08 * a + .5 * math.sin(2 * math.pi * 6 * t2) * math.exp(-t2 / .12) + .45 * math.sin(2 * math.pi * 31 * t2) * math.exp(-t2 / .035)), ('bend_out', .15 + .75 * g[0] * math.sin(2 * math.pi * 5.2 * t2) * math.exp(-t2 / .12) + .55 * math.sin(2 * math.pi * 26 * t2 + .3) * math.exp(-t2 / .035) * (t2 > 0))):
                if nm in ks: ks[nm].value = v; ks[nm].keyframe_insert('value', frame=f)
def animate(c, rig, F):
    """everything keyed on film frames F, pure function of the frame"""
    pr = bpy.context.preferences.edit; pr.keyframe_new_interpolation_type = 'LINEAR'; rep = []; Dn = {}
    for f in F: Dn[f] = solve(pose(f)); samurai.apply(rig, Dn[f], f); samurai.apply_cloth(c, 'B_DRAW', Dn[f], f)
    ks_ms = c.get('CLOTH_keys_ms')
    for o in c.all_objects:
        sk = getattr(o.data, 'shape_keys', None)
        if o.get('part') == 'CLOTH' and sk and not sk.use_relative and len(sk.key_blocks) > 1:      # ordinary relative keys: absolute ones (eval_time) crash Blender now and then
            ms = list(ks_ms); sk.use_relative = True; kb = sk.key_blocks
            for b_ in kb: b_.relative_key = kb[0]; b_.slider_min, b_.slider_max = 0., 1.
            prev = None
            for f in F:
                t_ = min(ms[-1], max(ms[0], path.tw(f) * 1000)); i = min(len(ms) - 2, max(0, int(np.searchsorted(ms, t_, side='right')) - 1)); u = (t_ - ms[i]) / (ms[i + 1] - ms[i])
                for j in range(1, len(kb)): kb[j].value = 1 - u if j == i else u if j == i + 1 else 0.; kb[j].keyframe_insert('value', frame=f)
            continue
        if o.get('part') == 'HANDS' and o.get('hand') == 'R' and sk:
            kb = sk.key_blocks
            for f in F:      # open1 = open, open2 = half.  f1-97: the grip tightens; then the thumb is torn open by the string
                t = tau(f); h = ss(0, .0032, t); w = ss(.004, .040, t); kb['open1'].value = w; kb['open2'].value = h * (1 - w) + (.05 - .08 * ss(20, 96, f)) * (1 - h)
                kb['open1'].keyframe_insert('value', frame=f); kb['open2'].keyframe_insert('value', frame=f)
    samurai.apply(rig, Dn[97]); bpy.context.view_layer.update(); sode(c, rig, F)
def grime(m):
    """MASK_oni after a night of war: soot in patches and in every fold, more chips on the ridges, lacquer gone dull, rime caught in some wrinkles"""
    nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    def M(op, *a):
        x = N.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate(a): (setattr(x.inputs[i], 'default_value', v) if isinstance(v, (int, float)) else L.new(v, x.inputs[i]))
        return x.outputs[0]
    def R(v, a, b_, c=0., d=1.):
        x = N.new('ShaderNodeMapRange'); x.interpolation_type = 'SMOOTHSTEP'; L.new(v, x.inputs['Value'])
        for k, w in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b_, c, d)): x.inputs[k].default_value = w
        return x.outputs['Result']
    def at(n): x = N.new('ShaderNodeAttribute'); x.attribute_name = n; return x
    def noise(sc, det, off=0.):
        x = N.new('ShaderNodeTexNoise'); v = N.new('ShaderNodeVectorMath'); v.operation = 'ADD'; v.inputs[1].default_value = (off, off * .7, -off); L.new(rco, v.inputs[0]); L.new(v.outputs[0], x.inputs['Vector']); x.inputs['Scale'].default_value = sc; x.inputs['Detail'].default_value = det; x.inputs['Roughness'].default_value = .65; return x.outputs[0]
    def mix(f, a, col):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; ip = [i for i in x.inputs if i.enabled]; L.new(f, ip[0]); L.new(a, ip[1]); ip[2].default_value = (*col, 1); return next(o for o in x.outputs if o.enabled)
    rco = at('rco').outputs['Vector']; cav = at('cav').outputs['Fac']; high = at('high').outputs['Fac']; big, mid, fine = noise(17., 5, 3.), noise(75., 5, 1.), noise(520., 4, 2.)
    chip = R(M('ADD', M('ADD', M('MULTIPLY', high, .55), M('MULTIPLY', mid, .9)), M('MULTIPLY', fine, .22)), 1.02, 1.07); soot = M('MULTIPLY', M('MAXIMUM', R(M('ADD', big, M('MULTIPLY', M('SUBTRACT', mid, .5), .7)), .42, .68), R(M('ADD', cav, M('MULTIPLY', M('SUBTRACT', mid, .5), .6)), .22, .62)), .80)
    rime = M('MULTIPLY', M('MULTIPLY', R(M('ADD', cav, M('MULTIPLY', M('SUBTRACT', fine, .5), .7)), .26, .50), R(M('ADD', big, M('MULTIPLY', M('SUBTRACT', mid, .5), .5)), .54, .40)), R(fine, .38, .60, .0, .62))
    c0 = b.inputs['Base Color'].links[0].from_socket; k_ = N.new('ShaderNodeVectorMath'); k_.operation = 'MULTIPLY'; L.new(c0, k_.inputs[0]); k_.inputs[1].default_value = (.60, .42, .42); c = mix(chip, k_.outputs[0], (.010, .008, .008)); c = mix(soot, c, (.007, .006, .006)); c = mix(rime, c, (.44, .48, .53)); L.new(c, b.inputs['Base Color'])
    r0 = b.inputs['Roughness'].links[0].from_socket; L.new(M('MINIMUM', M('ADD', M('ADD', r0, M('MULTIPLY', soot, .30)), M('ADD', .24, M('MULTIPLY', M('ADD', chip, rime), .30))), .9), b.inputs['Roughness'])
    k0 = b.inputs['Coat Weight'].links[0].from_socket; L.new(M('MULTIPLY', M('MULTIPLY', k0, .72), M('SUBTRACT', 1., M('MINIMUM', M('ADD', M('ADD', M('MULTIPLY', soot, .9), chip), rime), 1.))), b.inputs['Coat Weight'])
    q0 = b.inputs['Coat Roughness'].links[0].from_socket; L.new(M('ADD', M('MULTIPLY', q0, .7), M('MULTIPLY', mid, .10)), b.inputs['Coat Roughness']); b.inputs['Specular IOR Level'].default_value = .22      # deep urushi: no broad sheen, only small hard lights in the top coat
def tarnish(m):
    """MASK_gold: old gold leaf, brown in the roots and hollows, dull"""
    nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); rco = N.new('ShaderNodeAttribute'); rco.attribute_name = 'rco'; cv = N.new('ShaderNodeAttribute'); cv.attribute_name = 'cav'; ro = N.new('ShaderNodeAttribute'); ro.attribute_name = 'root'
    x = N.new('ShaderNodeTexNoise'); L.new(rco.outputs['Vector'], x.inputs['Vector']); x.inputs['Scale'].default_value = 140.; x.inputs['Detail'].default_value = 6.; x.inputs['Roughness'].default_value = .68
    a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L.new(cv.outputs['Fac'], a.inputs[0]); a.inputs[1].default_value = .55; L.new(x.outputs[0], a.inputs[2]); a2 = N.new('ShaderNodeMath'); a2.operation = 'MULTIPLY_ADD'; L.new(ro.outputs['Fac'], a2.inputs[0]); a2.inputs[1].default_value = .30; L.new(a.outputs[0], a2.inputs[2])
    f = N.new('ShaderNodeMapRange'); f.interpolation_type = 'SMOOTHSTEP'; L.new(a2.outputs[0], f.inputs['Value']); f.inputs['From Min'].default_value = .42; f.inputs['From Max'].default_value = .78
    def put(name, dark, mul):
        i = b.inputs[name]; src = i.links[0].from_socket if i.is_linked else None; v = i.default_value
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA' if name == 'Base Color' else 'FLOAT'; ip = [q for q in mx.inputs if q.enabled]; L.new(f.outputs['Result'], ip[0])
        if name == 'Base Color':
            k = N.new('ShaderNodeVectorMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = mul
            if src: L.new(src, k.inputs[0])
            else: k.inputs[0].default_value = tuple(v)[:3]
            L.new(k.outputs[0], ip[1]); ip[2].default_value = (*dark, 1)
        else:
            k = N.new('ShaderNodeMath'); k.operation = 'ADD'; k.inputs[1].default_value = mul
            if src: L.new(src, k.inputs[0])
            else: k.inputs[0].default_value = v
            L.new(k.outputs[0], ip[1]); ip[2].default_value = dark
        L.new(next(q for q in mx.outputs if q.enabled), i)
    put('Base Color', (.075, .038, .014), (.62, .50, .40)); put('Roughness', .72, .14)
def soften(o, small=45, rounds=6):
    """snow cap without splinters: loose crumbs and one-cell tongues go, the edge is rounded and thinned out"""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(3):      # tongues: faces held by one neighbour only
        d = [f for f in bm.faces if sum(len(e.link_faces) > 1 for e in f.edges) < 2]
        if not d: break
        bmesh.ops.delete(bm, geom=d, context='FACES')
    bm.verts.ensure_lookup_table(); seen = set(); kill = []
    for v in bm.verts:
        if v in seen: continue
        st, isl = [v], []; seen.add(v)
        while st:
            q = st.pop(); isl.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w not in seen: seen.add(w); st.append(w)
        if len(isl) < small: kill += isl
    if kill: bmesh.ops.delete(bm, geom=kill, context='VERTS')
    for _ in range(rounds):
        new = {}
        for v in bm.verts:
            bd = v.is_boundary; nb = [e.other_vert(v).co for e in v.link_edges if (not bd or e.is_boundary)]
            if nb: new[v] = v.co.lerp(sum(nb, Vector()) / len(nb), .5 if bd else .35)
        for v, q in new.items(): v.co = q
    bm.to_mesh(o.data); n = len(bm.verts); bm.free()
    if n:
        o.data.shade_smooth(); m = o.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = 1
    return n
def winter(c, rig):
    """an hour in the snow (WORLD's frost.py), on the pose of f97. Caps only stay on rigid pieces"""
    import frost; loc = {}
    for o in c.all_objects:      # linked meshes cannot keep the snow attributes: own copy
        if o.type == 'MESH' and o.data.library:
            if o.data not in loc: loc[o.data] = o.data.copy()
            o.data = loc[o.data]
    print('LOCAL', len(loc)); bpy.data.orphans_purge(do_recursive=True)
    skip = lambda o: o.get('part') == 'MASK' and ('_eye' in o.name or '_skin' in o.name)      # living skin and eyes stay free of snow
    for o in c.all_objects:      # the mask is warm from inside: hardly any snow; the throat lames under it are sheltered by the chin
        if o.type != 'MESH' or o.get('part') != 'MASK' or skip(o): continue
        sn, fr = (.16, .34) if 'yodare' in o.name else (.05, .12)
        for sl in o.material_slots:
            if sl.material and sl.material.node_tree:
                on = sl.material.name.startswith('MASK_oni') and '~s' not in sl.material.name; gd = sl.material.name.startswith('MASK_gold') and '~s' not in sl.material.name; sl.material = frost.dress(sl.material, sn, fr, 0.)
                if on and '--clean' not in A: grime(sl.material)
                if gd and '--clean' not in A: tarnish(sl.material)
    todo = [o for o in c.all_objects if (o.name.split('_')[0] != 'POSE' or 'under' in o.name) and not skip(o)]; sode = [o for o in todo if 'sode' in o.name]; n = 0; fr_, cell = float(opt('--frost', .6)), .003      # 3 mm grid: soft edges on horns and rims
    caps = frost.apply(None, [o for o in todo if o not in sode], snow=float(opt('--snow', .33)), frost=fr_, mud=.45, caps=True, cell=cell) + frost.apply(None, sode, snow=float(opt('--sode', .20)), frost=.42, mud=.45, caps=True, cell=cell, seed=3)      # the guards swing: most of their snow has slid off
    for k in caps:
        p_ = k.parent; bad = p_ is None or 'yodare' in p_.name or p_.get('part') == 'MASK' or any(m.type == 'ARMATURE' for m in p_.modifiers) or p_.get('part') in ('CLOTH', 'CLOTH_UNDER') or (p_.get('part') == 'HANDS' and p_.get('hand') == 'R')
        if not bad: bad = soften(k) < 60
        if bad: bpy.data.objects.remove(k); n += 1
        else: k['part'] = 'SNOW'; k['bone_of'] = p_.name
    print('WINTER caps', len(caps), 'dropped', n)
POSE_ = pose(); samurai.POSES['B_DRAW'] = POSE_
def tube(name, pts, rad, mat, n=8, squash=1., coll_=None):
    return samurai.tube(name, pts, [rad] * len(pts) if np.isscalar(rad) else rad, coll_ or bpy.context.scene.collection, mat, None, n, squash)
def bow_proxy(f=97):
    c = coll('BOW_PROXY'); p = BOW['pos'][int(f)]; m = samurai.mat('ARCHER_px_bow', (.03, .028, .026), .4); st = samurai.mat('ARCHER_px_string', (.5, .45, .35), .7); ar = samurai.mat('ARCHER_px_arrow', (.18, .10, .05), .4); fe = samurai.mat('ARCHER_px_steel', (.7, .72, .75), .2, 1)
    q = [Vector((a, BOW_Y, b)) for a, b in p[:NB]]; tube('ARCHER_px_stave', q, [.013] * NB, m, 10, .8, c); s = [Vector((a, BOW_Y * min(1, abs(b - 1.5) / .5) * 1., b)) for a, b in np.r_[p[:1], p[NB:], p[NB - 1:NB]]]; tube('ARCHER_px_str', s, .0016, st, 6, 1, c)
    n = nock(f); tube('ARCHER_px_shaft', [n, Vector((n.x + L_ARROW - .075, 0, 1.5))], .00425, ar, 8, 1, c); samurai.mesh('ARCHER_px_head', [(n.x + L_ARROW, 0, 1.5), (n.x + L_ARROW - .045, .013, 1.5), (n.x + L_ARROW - .08, .004, 1.5), (n.x + L_ARROW - .08, -.004, 1.5), (n.x + L_ARROW - .045, -.013, 1.5), (n.x + L_ARROW - .045, 0, 1.504), (n.x + L_ARROW - .045, 0, 1.496)], [(0, 1, 5), (0, 5, 4), (1, 2, 5), (2, 3, 5), (3, 4, 5), (1, 0, 6), (0, 4, 6), (2, 1, 6), (3, 2, 6), (4, 3, 6)], c, fe, None, False); return c
if __name__ == "__main__" and '--solve' in A:
    for f in (1, 50, 97, 100, 103, 106, 109, 113, 118, 130, 160):
        rep = []; D = solve(pose(f), rep); W = samurai.place_matrix(pose()); print('f', f, 'tau %.4f' % tau(f), ' | '.join(rep)); print('   ', *[(b, tuple(round(x, 3) for x in W @ D[b] @ samurai.J[b][0])) for b in ('head', 'upperarm.L', 'hand.L', 'upperarm.R', 'forearm.R', 'hand.R')])
        X = (W @ D['head']).to_3x3(); print('HEAD', f, 'fwd', tuple(round(q, 4) for q in X @ Vector((0, -1, 0))), 'eye', tuple(round(q, 4) for q in W @ D['head'] @ Vector((0, -.12, 1.62))))
if __name__ == "__main__" and '--json' in A:      # pose for the cloth sim: bones in world space, wind = FIRE's
    D = solve(pose(97)); W = samurai.place_matrix(pose()); samurai.reset(); c = samurai.append_collection("publish/BODY.blend", "BODY"); rig = samurai.fix_rig(c, "RIG_B")
    json.dump(dict(bones={b.name: [list(r) for r in W @ D[b.name] @ b.matrix_local] for b in rig.data.bones if b.name in D}, mode='STANCE', wind=[-.3, 1.2, 0]), open(P('work/ARCHER/cloth/data/pose_B_DRAW.json'), 'w')); print('JSON ok')
if __name__ == "__main__" and '--build' in A:
    want = opt('--parts'); samurai.SKIP = set(samurai.PARTS) - set(want.split(',')) if want else {'HAIR'}
    samurai.publish = lambda n: None      # saved by hand below
    import time; t0 = time.time(); r = samurai.build('B_DRAW'); c = bpy.data.collections['SAM_B_DRAW']; rig = next(o for o in c.all_objects if o.type == 'ARMATURE' and 'who' in o); print('T build %.0f' % (time.time() - t0))
    if not want or 'HAIR' in want: hair(c, rig)
    if '--nofrost' not in A: winter(c, rig); print('T frost %.0f' % (time.time() - t0))
    if '--noanim' not in A: animate(c, rig, [float(f) for f in range(0, 173)]); print('T anim %.0f' % (time.time() - t0))
    if '--publish' in A:
        import common; common.publish('SAM_B_DRAW'); print('T pub %.0f' % (time.time() - t0))
    if opt('--save'): bow_proxy(); bpy.ops.wm.save_as_mainfile(filepath=P(opt('--save')), compress=True)
    if '--views' in A:
        sys.argv = sys.argv[:sys.argv.index('--') + 1]; import views; views.go('px')

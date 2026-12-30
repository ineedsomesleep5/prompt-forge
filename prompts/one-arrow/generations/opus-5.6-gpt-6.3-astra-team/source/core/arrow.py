"""ONE ARROW: both arrows. Owner ARROW.  Pure-python part works without bpy.
Arrow-local frame: X = flight direction, POINT at (0,0,0), shaft runs to -X, nock end at x = -1.000.  s = -x = metres behind the point.
blade 0-.080 | neck .080-.092 | head binding .092-.122 | shaft RADIUS .00425 | nodes .285 .53 .775 | feathers .84-.985 | nock .985-1.0
arrow.pose(f) -> (tip xyz, roll)     arrow.point(f, s, r=0, ang=0) -> world position of a point s behind the tip ON THE BENT shaft (string, hand, smoke, embers)
arrow.foe_tip(f) -> (x,y,z) point of the enemy arrow (flies along -X)      arrow.flex(f) -> bending amounts"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import path
RANGE = (1, 846); L = 1.0; HEAD = .08; FIST = .215; R = .00425
FOE_K = .95; FOE_RANGE = (545, 690)
ROLL_A = math.radians(62)            # roll at the string: blade normal (local +Z) looks to the arrow's right (-Y) and up a little
ROLL_END = math.radians(70)          # at the catch: flat faces -Y and 20 deg up (CATCH, camera on -Y)
def _ss(a, b, x): t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)
_S1 = path.spin(864)
_K = round((_S1 + ROLL_A - ROLL_END) / math.pi) * math.pi + ROLL_END - ROLL_A      # total turn, lands exactly on ROLL_END (blade is symmetric: half turns count)
def roll(f):
    """even spin, but before the clash and on the approach to A it slips quickly through the edge-on view and shows its flats longer (the point must be found at once)"""
    r = ROLL_A + path.spin(f) / _S1 * _K
    for a, b, c, d, re in ((484, 506, 574, 598, -5.), (692, 712, 748, 768, -19.)):      # re = roll at which the lens sees the blade edge-on there
        if a < f < d: r += .31 * _ss(a, b, f) * (1 - _ss(c, d, f)) * math.sin(2 * (r - math.radians(re)))
    return r
def phi1(s):
    """half wave between point and nock; the head stays straight"""
    return math.sin(math.pi * s / L) if s > HEAD else s / HEAD * math.sin(math.pi * HEAD / L)
def phi2(s): return math.sin(2 * math.pi * s / L) if s > HEAD else s / HEAD * math.sin(2 * math.pi * HEAD / L)
def _cl(b, k, u): return .5 * (math.cosh(b * u) - math.cos(b * u) - k * (math.sinh(b * u) - math.sin(b * u)))
def phi3(s): u = max(0., (s - FIST) / (L - FIST)); return _cl(1.8751, .7341, u)       # cantilever from the fist, 1 at the nock
def phi4(s): u = max(0., (s - FIST) / (L - FIST)); return _cl(4.6941, 1.0185, u)
ENV = [(97, .055), (108, .057), (118, .056), (127, .047), (135, .034), (146, .017), (160, .012), (180, .007), (200, .003), (230, .0014), (864, .0014)]      # size of the swing, metres
def _curve(K, f):
    for (a, u), (b, v) in zip(K, K[1:]):
        if f <= b: return u + (v - u) * _ss(a, b, f)
    return K[-1][1]
def flex(f):
    """dict: y1,z1 (first mode, metres, world Y/Z), y2,z2 (second mode), oy,oz (whole arrow shifts against the bend), c1,c2 (tail after the catch, world Z), cy"""
    q = max(0., path.tip(f)[0] - .85); fr = path.EV["release"]; hand = path.EV["hand_shut"]
    if f <= fr: q = 0.
    keep = 1 - _ss(hand - 6, path.EV["arrow_stopped"], f)
    # the lens looks along Y at f97-150: the big whip is up/down.  the string buckles the shaft UP over the fist (nock still pinned), then it whips free, 2.4 swings by f135
    q0 = .73; th = math.pi * q / q0 if q < q0 else math.pi + 2 * math.pi * (q - q0) / .95; en = _curve(ENV, f)
    b = en * math.sin(th); a = .26 * en * math.sin(th + .9) * _ss(.02, .35, q)
    c = .16 * en * math.sin(2 * math.pi * q / .345) * math.exp(-q / 1.8); free = .52 * _ss(q0 - .08, q0 + .06, q)
    d = dict(y1=a * keep, z1=b * keep, y2=.4 * c * keep, z2=c * keep, oy=-a * free * keep, oz=-b * free * keep, c1=0., c2=0., cy=0.)
    h0 = path.EV["arrow_stopped"] - 3.      # f769: it hits the fist's grip at full speed
    if f > h0:
        t = path.tw(f) - path.tw(h0); w = 2 * math.pi; u = f - h0; calm = 1 - _ss(794, 815, f)
        d["c1"] = -.015 * math.exp(-t / .30) * math.sin(w * 12.5 * t) * calm; d["cy"] = .006 * math.exp(-t / .25) * math.sin(w * 13.4 * t) * calm      # the tail swings through once, slowly (world clock)
        d["c2"] = .0078 * math.exp(-u / 11.5) * math.sin(w * u / 8.4) * _ss(0, 1.2, u)      # the shiver: three swings f770-795, 7 mm at first
        if f > 816: u = f - 817; d["oz"] += .0003 * math.exp(-max(u, 0) / 9.) * math.sin(w * u / 5.2) * _ss(816, 818, f)      # last tremor of the point, real time
    return d
def pose(f):
    x, y, z = path.tip(f); d = flex(f); return (x, y + d["oy"], z + d["oz"]), roll(f)
def _rot(f):
    ax = path.axis(f); return math.atan2(ax[2], ax[0])
def bend(f, s):
    """(y, z) of the bent centre line in world axes, s behind the point"""
    d = flex(f); return d["y1"] * phi1(s) + d["y2"] * phi2(s) + d["cy"] * phi3(s), d["z1"] * phi1(s) + d["z2"] * phi2(s) + d["c1"] * phi3(s) + d["c2"] * phi4(s)
def point(f, s, r=0., ang=0.):
    (x, y, z), ro = pose(f); by, bz = bend(f, s); a = ang + ro; by += r * math.cos(a); bz += r * math.sin(a); p = _rot(f); c, sn = math.cos(p), math.sin(p)
    return (x - s * c - bz * sn, y + by, z - s * sn + bz * c)
def foe_dx(f): return FOE_K * (64. - path.tip(f)[0])
def foe_tip(f): return (64. + foe_dx(f), .0011, path.tip(path.EV["points_meet"])[2] + .0004 + .012 * max(0., foe_dx(f)) / 7.)

# ------------------------------------------------------------------ blender
def _keys(idb, dp, frames, vals, index=0):
    import bpy
    ad = idb.animation_data or idb.animation_data_create()
    if not ad.action:
        ad.action = bpy.data.actions.new("ARROW_" + idb.name); sl = ad.action.slots.new(idb.id_type, idb.name); ad.action_slot = sl
    act = ad.action
    lay = act.layers[0] if act.layers else act.layers.new("L"); st = lay.strips[0] if lay.strips else lay.strips.new(type='KEYFRAME')
    cb = st.channelbag(ad.action_slot, ensure=True)
    fc = cb.fcurves.find(dp, index=index)
    if fc: cb.fcurves.remove(fc)
    fc = cb.fcurves.new(dp, index=index); n = len(frames); fc.keyframe_points.add(n); co = [0.] * (2 * n); co[0::2] = [float(x) for x in frames]; co[1::2] = [float(v) for v in vals]
    fc.keyframe_points.foreach_set("co", co); fc.keyframe_points.foreach_set("interpolation", [1] * n); fc.update()
def _frames():
    a = [float(f) for f in range(-1, 96)] + [f / 2 for f in range(192, 1520)] + [f / 4 for f in range(3040, 3464)]; return sorted(set(a))
def _lerp(K, f):
    if f <= K[0][0]: return K[0][1]
    for (a, u), (b, v) in zip(K, K[1:]):
        if f <= b: return u + (v - u) * (f - a) / (b - a)
    return K[-1][1]
STATE = {   # what the flight does to the arrow (custom properties, read by the materials)
    "frost": [(1, 1.), (97, 1.), (112, .86), (440, .80), (468, .42), (486, .0), (590, .0), (640, .45), (700, .72), (740, .85), (768, .85)],
    "soot": [(468, 0.), (492, 1.), (864, 1.)],
    "ember": [(468, 0.), (484, 1.), (504, .85), (552, .42), (575, .16), (590, .0), (864, .0)],
    "mir": [(1, 1.), (31, 1.), (37, .75), (44, .0), (864, 0.)],
    "close": [(1, 0.), (486, 0.), (500, .55), (690, .7), (750, 1.), (864, 1.)],      # B7/B8: whetstone lines, fire on the edge
    "mir2": [(1, 0.), (768, 0.), (790, 1.), (864, 1.)],      # the burning field once more, in the upper flat
    "ready": [(1, 0.), (530, 0.), (542, .30), (576, .35), (588, 1.), (601, 1.), (605, 0.), (864, 0.)],      # last look before the points meet: cold edge, fire in the lower facet
    "fric": [(1, 0.), (646, 0.), (656, 1.), (664, .95), (677, .38), (690, 0.), (864, 0.)],      # friction heat on both edges after the split
    "env": [(1, 0.), (112, 0.), (124, 1.), (864, 1.)],      # steel mirrors the panorama of our own world (work/ARROW/mats.py field())
    "enva": [(1, 1.), (400, 1.), (480, 0.), (864, 0.)], "envc": [(1, 0.), (640, 0.), (690, 1.), (864, 1.)],
    "efire": [(1, 0.), (744, 0.), (758, .9), (770, .7), (781, 1.), (790, .75), (799, .95), (809, .7), (819, 1.), (828, .8), (838, 1.), (848, .8), (864, .8)],
    "wet": [(1, 1.), (97, 1.), (104, .0), (864, 0.)],
    "dust": [(604, 0.), (650, 1.), (864, 1.)]}
def drive(objs, foe=False):
    """key an arrow (objects of ARROW_A / ARROW_FOE) onto the flight"""
    import bpy
    F = _frames(); root = [o for o in objs if o.parent is None or o.parent not in objs]
    e = bpy.data.objects.new("ARROW_ROOT_" + ("FOE" if foe else "A"), None); e.rotation_mode = 'XYZ'; e.empty_display_size = .05
    for o in root: o.parent = e; o.matrix_parent_inverse.identity()
    if foe:
        T = [foe_tip(f) for f in F]
        for i in range(3): _keys(e, "location", F, [t[i] for t in T], i)
        _keys(e, "rotation_euler", F, [1.1 - 1.7 * foe_dx(f) for f in F], 0); e.rotation_euler = (0, 0, math.pi); _keys(e, "rotation_euler", F, [math.pi] * len(F), 2); return e
    P = [pose(f) for f in F]; D = [flex(f) for f in F]
    for i in range(3): _keys(e, "location", F, [p[0][i] for p in P], i)
    # XYZ euler = Rz(0) Ry(pitch) Rx(roll): rolls first, then tilts to the path
    _keys(e, "rotation_euler", F, [p[1] for p in P], 0); _keys(e, "rotation_euler", F, [-_rot(f) for f in F], 1)
    co = [math.cos(p[1]) for p in P]; si = [math.sin(p[1]) for p in P]
    def body(y, z): return [y_ * c + z_ * s for y_, z_, c, s in zip(y, z, co, si)], [-y_ * s + z_ * c for y_, z_, c, s in zip(y, z, co, si)]
    y1, z1 = body([d["y1"] for d in D], [d["z1"] for d in D]); y2, z2 = body([d["y2"] for d in D], [d["z2"] for d in D]); y3, z3 = body([d["cy"] for d in D], [d["c1"] for d in D]); y4, z4 = body([0.] * len(D), [d["c2"] for d in D])
    fl = lambda f: 0. if f <= path.EV['release'] or f >= path.EV['arrow_stopped'] + 20 else _curve([(97, 0.), (103, .0024), (130, .0020), (200, .0011), (470, .0010), (600, .0011), (764, .0010), (772, .0022), (796, 0.)], f)      # flutter of the feathers, metres
    val = dict(FLS=[fl(f) * math.sin(2 * math.pi * f / 6.4) for f in F], FLC=[fl(f) * math.cos(2 * math.pi * f / 6.4) for f in F], F1Y=y1, F1Z=z1, F2Y=y2, F2Z=z2, F3Y=y3, F3Z=z3, F4Y=y4, F4Z=z4)
    done = set()
    for o in objs:
        if o.type != 'MESH': continue
        for k, K in STATE.items():
            if k in o.keys(): _keys(o, f'["{k}"]', [K[0][0] - 1] + [x[0] for x in K] + [K[-1][0] + 1], [K[0][1]] + [x[1] for x in K] + [K[-1][1]])
        if "cx" in o.keys() and "HEAD" in o.name:
            import cam; LC = [cam.at(f)["loc"] for f in F]
            for i, k in enumerate("xyz"): _keys(o, f'["c{k}"]', F, [l[i] for l in LC])
        sk = o.data.shape_keys
        if sk and sk.name not in done:
            done.add(sk.name)
            for n, v in val.items():
                if n in sk.key_blocks: _keys(sk, f'key_blocks["{n}"].value', F, v)
    return e
def build(S):
    f0, f1 = getattr(S, "f0", 1), getattr(S, "f1", 864); out = {}
    c = S.append("publish/ARROW.blend", "ARROW_A")
    if c: out["root"] = drive(list(c.all_objects)); S.scene.collection.objects.link(out["root"])
    if c: S.show([o for o in c.all_objects if "DROPS" in o.name], 1, 104)      # the melt water is thrown off at the release
    if c and S.needs(1, 100):          # B1 macro: a few real grown crystals (WORLD) on shaft, silk and the back of the head
        try:
            import frost, bpy; bpy.context.view_layer.update(); O = {o.name.split("_")[2].split(".")[0]: o for o in c.all_objects if o.name.startswith("ARROW_A_")}; h, sh = O["HEAD"], O["SHAFT"]; t = h.matrix_world.translation
            for q in (frost.crystals(S, [h], n=9, size=(.0007, .0019), up=.05, near=(t.x - .068, t.y, t.z), r=.034, seed=3, name="ARROW_CRYSTALS_HEAD"), frost.crystals(S, [sh], n=42, size=(.0008, .0024), near=(t.x - .20, t.y, t.z), r=.19, seed=5, name="ARROW_CRYSTALS_SHAFT")):
                if q: S.show([q], 1, 99)
        except Exception as e: S.warn(f"arrow crystals: {e!r}")
    try:
        import arrow_fx; out["fx"] = arrow_fx.build(S)
    except Exception as e: import traceback; traceback.print_exc(); S.warn(f"arrow_fx: {e!r}")
    return out
if __name__ == "__main__":
    for f in (1, 97, 100, 103, 106, 110, 115, 120, 130, 150, 240, 430, 560, 602, 640, 768, 776, 800, 816, 818, 820, 834): print(f, [round(v, 4) for v in pose(f)[0]], round(math.degrees(roll(f)) % 360), {k: round(v * 1000, 1) for k, v in flex(f).items()}, "foe", round(foe_tip(f)[0], 2))

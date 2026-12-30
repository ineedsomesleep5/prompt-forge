"""CLOSING TIME: the only source of truth for how every lamp behaves, per frame. Owner: LIGHT.

Pure Python + numpy (sound, tests):
    import power
    c = power.curve("tube", "B3", "SHELL_tube_B3_02")      # .lit[1440] .rgb[1440,3] .cath[1440] .fate .hits (frames of each stutter/catch) .on .off
    power.level("neon", "RECORD_SIGN_01", "name", 300)      -> (brightness 0..1.2, (r,g,b))

In Blender (the master calls exactly one thing, after all collections are appended):
    power.apply(scene)       keys lit / lit_rgb / cath on every tagged object and every LIGHT lamp, adds lamps for signs and screens,
                             patches emissive materials (no double light, no fireflies), sets exposure ride, AgX look and Cycles settings.

What an emitting object may read in its shader (Attribute node, type OBJECT):
    "lit"      0..1.2   brightness. MUST multiply the emission strength (ct.lit_node does it)
    "lit_rgb"  colour   tint that changes over time (cold tube is pink, mercury starts violet, a bulb starts red). Multiply your emission colour by it
    "cath"     0..1     orange glow at the two ends of a tube
common/lampmat.py has finished materials for tube, diffuser, neon, sign box, bulb, mercury, led that already do all of this.

Optional object properties next to ct.tag_lamp:  ct_fate  'ok' | 'dead' | 'flutter' | 'ends' (force a tube's fate, or a dead neon letter)
    ct_rgb (r,g,b) linear colour of the light it throws    ct_chase (index, count, step frames) running bulbs    ct_lamp 0 = throws no light of its own"""
import sys, os, math, zlib, json
sys.path.insert(0, r"{{FOLDER}}/common")
import numpy as np
import ct
bpy = ct.bpy
N = ct.F_END
F = np.arange(1, N + 1)
WB = 4350.0          # camera white balance in kelvin. Every colour below is as this camera sees it.

# ------------------------------------------------------------ colour
def _planck_xyz(K):
    K = float(K)
    x = (-0.2661239e9/K**3 - 0.2343589e6/K**2 + 0.8776956e3/K + 0.179910) if K < 4000 else (-3.0258469e9/K**3 + 2.1070379e6/K**2 + 0.2226347e3/K + 0.240390)
    y = (-1.1063814*x**3 - 1.34811020*x**2 + 2.18555832*x - 0.20219683) if K < 2222 else (-0.9549476*x**3 - 1.37418593*x**2 + 2.09137015*x - 0.16748867) if K < 4000 else (3.0817580*x**3 - 5.87338670*x**2 + 3.75112997*x - 0.37001483)
    return np.array([x / y, 1.0, (1 - x - y) / y])
_M = np.array([[3.2406, -1.5372, -0.4986], [-0.9689, 1.8758, 0.0415], [0.0557, -0.2040, 1.0570]])
LUM = np.array([.2126, .7152, .0722])
def kelvin(K, tint=0.0, wb=WB):
    """linear sRGB of a lamp of K kelvin seen by a camera balanced for wb, luminance 1. tint > 0 greener, < 0 pinker"""
    c = np.maximum(_M @ _planck_xyz(max(K, 1700)), .002) / np.maximum(_M @ _planck_xyz(wb), .002)
    c = c * np.array([1 - .5 * tint, 1 + .5 * tint, 1 - .5 * tint]); return c / float(c @ LUM)
def norm(c): c = np.asarray(c, float); return c / max(float(c @ LUM), 1e-6)

# ------------------------------------------------------------ when
def load_events(): return ct.events()
_EV = None
def _events(i):
    global _EV
    if _EV is None:
        _EV = {}
        for e in ct.events(): _EV.setdefault(e["id"], []).append(e)
    return _EV.get(i, [])
def window(ev):
    """(on frame, off frame) of an event id or bank id. 'ALWAYS' = never off"""
    if ev == "ALWAYS": return -10000, 10**6
    if ev in ct.BANKS: x, a, b = ct.BANKS[ev]; on, off = ct.f(a), ct.f(b)
    else: on = off = None
    for e in _events(ev):
        on = int(e["frame"])
        if e.get("end") and int(e["end"]) > on + 1: off = int(e["end"])
        elif off is None and e.get("bank") in ct.BANKS: off = ct.f(ct.BANKS[e["bank"]][2])
    if on is None: return None
    for e in _events("OFF_" + ev): off = int(e["frame"])
    return on, (off if off is not None else 10**6)

CLOCK_LEVEL = .20     # times MACHINES' plate factor 2.4
SICK = dict(B4=.80, WEST=.35)      # banks whose tubes catch and then die again: one dark bay between X 19 and 24, so that the shops own it
FALLBACK = {}        # id -> (on second, off second): only used while events.json has no such id
def _prefix_window(ev):
    p = ev.split("_")[0]
    beat = dict(RECORD=11.0, TV=14.1, FASHION=17.2, ARCADE=19.6, CAB=20.2, CLAW=21.4, ROCKET=21.9, PALM=36.2, FROND=36.7, MENU=37.6, FOUNTAIN=8.3, CLOCK=4.0,
                JEWEL=14.9, SHOES=20.9, PRETZEL=10.2, TRAVEL=16.8, LISTEN=12.3, PENDANT=-400)
    a = beat.get(p, 9.0); r = _rng(ev).uniform(0, 1.1); return (ct.f(a + r) if a > 0 else -10000), ct.f(55.2)

class Curve:
    __slots__ = ("lit", "rgb", "cath", "fate", "hits", "on", "off", "kind", "ev")
FATE = dict(SHELL_PHONES_TUBE="ok"); LEVEL = dict(SHELL_PHONES_SIGN=.7, SHELL_DIRECTORY=.8)              # lamps that must not be left to chance
HOLD = {"F1_N": (878, .34), "F1_S": (886, .26)}   # food court: from this frame on the bank holds at least this much, so nobody walks into the black
def over_time(c, name, ev):
    """slow changes of one lamp or circuit, body AND light (a mall that gets tired). look.json "body": object name, event or its first word -> [[seconds, gain], ...]"""
    if ev in HOLD and c.fate == "ok": f, v = HOLD[ev]; off = c.off if c.off <= N else N + 1; c.lit = np.where((F >= f) & (F < off), np.maximum(c.lit, v), c.lit)
    B = look().get("body", {}); k = B.get(name) or B.get(ev) or B.get(str(ev).split("_")[0])
    if k: k = np.array(k, float); c.lit = c.lit * _smooth(np.interp((F - 1) / ct.FPS, k[:, 0], k[:, 1]), 15)
    return c
def _rng(key): return np.random.default_rng(zlib.crc32(str(key).encode()))
def _smooth(x, k):
    if k < 2: return x
    w = np.hanning(k + 2)[1:-1]; w /= w.sum(); return np.convolve(np.pad(x, k, "edge"), w, "same")[k:-k]
def _put(a, f0, f1, v):
    i, j = max(int(f0) - 1, 0), min(max(int(f1) - 1, 0), N)
    if j > i: a[i:j] = v
def _mix(a, b, w): w = np.clip(w, 0, 1)[:, None]; return a * (1 - w) + b * w

def bank_of(ev):
    """'B3_BAR' -> 'B3', '' if ev is not part of a light bank"""
    b = str(ev).split("_")[0]; return b if b in ct.BANKS else ""
def curve(kind, ev, key="", fate=None, chase=None, lead=False):
    """The whole film for one lamp. key = the object's name: same name, same behaviour, on every machine"""
    w = window(ev) or _prefix_window(ev); on, off = w; g = _rng(f"{ev}|{key}"); c = Curve(); c.kind, c.ev, c.on, c.off = kind, ev, on, off
    L = np.zeros(N); C = np.zeros(N); H = []; T = (F - on) / ct.FPS; live = (F >= on) & (F < off); drift = 1 + .02 * _smooth(g.normal(size=N), 31) * 5
    rgb = np.ones((N, 3)); always = on < 0
    if kind == "tube":
        r = g.random(); fate = fate or ("ok" if lead and bank_of(ev) not in SICK else "dies" if lead else "dead" if r < .11 else "ends" if r < .23 else "flutter" if r < .29 else "ok")
        if bank_of(ev) in SICK and g.random() < SICK[bank_of(ev)] and fate == "ok": fate = "dies"
        q = g.random(); K, tint = (3750, -.16) if q < .12 else (4500, .20) if q < .24 else (float(g.normal(4300, 170)), float(g.normal(.14, .03)))
        full = float(g.uniform(.86, 1.08)) if g.random() > .16 else float(g.uniform(.5, .75)); warm = norm(kelvin(K, tint)); pink = norm(kelvin(3700, -.20))
        d = 0 if g.random() < .4 or lead else int(g.integers(1, 11)); f0 = on + d
        if always: L[:] = full; rgb[:] = warm; fate = "ok"
        elif fate != "dead":
            n = int(g.integers(2, 6)) if fate != "ends" else int(g.integers(1, 4)); p = f0
            for k in range(n):
                dur = int(g.integers(1, 4)); _put(L, p, p + dur, g.uniform(.22, .62)); H.append(int(p)); p += dur + int(g.integers(2, 8 if k < 2 else 5))
            if lead: L[on - 1:on + 1] = .85; L[on + 1:on + 3] = .12      # one tube per bank answers exactly on the frame the relay falls
            C[:] = np.clip((F - f0 + 1) / 7, 0, 1) * (F >= f0)
            if fate == "ends":            # cathodes glow, now and then it tries again
                p += int(g.integers(20, 90))
                while p < min(off, N):
                    _put(L, p, p + int(g.integers(1, 3)), g.uniform(.10, .28)); H.append(int(p)); p += int(g.integers(35, 260))
                C *= .85 + .15 * _smooth(g.random(N), 9); rgb[:] = pink
            else:
                H.append(int(p)); q = (F - p) / ct.FPS; tau = g.uniform(.75, 1.35); up = full * (.58 + .42 * (1 - np.exp(-np.maximum(q, 0) / tau)) / (1 - math.exp(-3)))
                L = np.where(F >= p, np.minimum(up, full * 1.03), L)
                if g.random() < .4: k = p + int(g.integers(2, 6)); _put(L, k, k + 1, full * .3)
                if fate == "dies":                      # catches, holds for a few seconds, then gives up: two flickers and only the cathodes are left
                    k = p + int(g.integers(40, 118)); L = np.where(F >= k, 0, L)
                    for _ in range(int(g.integers(2, 5))): H.append(int(k)); _put(L, k + 2, k + 2 + int(g.integers(1, 4)), g.uniform(.12, .5)); k += int(g.integers(5, 26))
                    j = k + int(g.integers(200, 420))
                    while j < min(off, N): _put(L, j, j + int(g.integers(1, 3)), g.uniform(.06, .2)); H.append(int(j)); j += int(g.integers(150, 420))
                if fate == "flutter": n1 = _smooth(g.random(N), 5) - .5; n2 = _smooth(g.random(N), 21) - .5; L = np.where(q > .6, L * np.clip(.82 + n1 * .55 + n2 * .8, .35, 1.05), L)
                rgb = _mix(np.tile(pink, (N, 1)), np.tile(warm, (N, 1)), q / g.uniform(1.6, 3.2)); C = np.where(q > 0, .12 + .88 * np.exp(-np.maximum(q, 0) / .5), C)
            L *= drift
    elif kind == "sign":              # plastic box with old tubes inside
        warm = norm(kelvin(float(g.normal(4000, 260)), float(g.normal(.02, .05)))); p = on; full = float(g.uniform(.82, 1.06)); fate = fate or "ok"
        for k in range(int(g.integers(1, 4))): dur = int(g.integers(1, 3)); _put(L, p, p + dur, g.uniform(.2, .5)); H.append(int(p)); p += dur + int(g.integers(2, 6))
        H.append(int(p)); q = np.maximum((F - p) / ct.FPS, 0); L = np.where(F >= p, full * (.6 + .4 * (1 - np.exp(-q / .9))), L) * drift; rgb[:] = warm
        if fate == "early":                       # tries for a second before its circuit is really there
            k = on - 32; H.clear()                    # the ordinary start further up is painted over below, so its moments are not real
            while k < on - 20: _put(L, k, k + int(g.integers(1, 3)), g.uniform(.2, .6)); H.append(int(k)); k += int(g.integers(3, 6))
            H.append(int(k)); L = np.where(F >= k, full * (.72 + .28 * (1 - np.exp(-np.maximum(F - k, 0) / 30))) * np.clip(.9 + (_smooth(g.random(N), 4) - .5) * .5, .4, 1.05), L)      # then it holds, unsteady, half a second before the bank
        if fate == "flutter": L *= np.clip(.78 + (_smooth(g.random(N), 4) - .5) * .7, .3, 1.05)
    elif kind == "mercury":
        s = np.maximum(T, 0); x = np.array([0, .3, 3, 6, 9, 12, 16, 20, 60]); sp = g.uniform(.9, 1.12); fate = fate or "ok"
        L = np.interp(s * sp, x, [.03, .05, .09, .17, .30, .50, .80, 1.0, 1.04]) * g.uniform(.88, 1.06); H.append(on)
        K = [norm([.50, .30, 1.0]), norm([.45, .42, 1.0]), norm([.42, .85, 1.0]), norm([.62, 1.0, .92]), norm(kelvin(5100, .07))]; tt = np.array([0, 2.5, 6.5, 12, 20])
        rgb = np.stack([np.interp(s * sp, tt, [k[i] for k in K]) for i in range(3)], 1); L *= drift
        if on < 0: L[:] = 1; rgb[:] = K[-1]
    elif kind == "neon":
        fate = fate or ("flutter" if g.random() < .10 else "ok"); p = on
        for k in range(int(g.integers(1, 5))): dur = int(g.integers(1, 4)); _put(L, p, p + dur, g.uniform(.15, .5)); H.append(int(p)); p += dur + int(g.integers(1, 5))
        H.append(int(p)); q = np.maximum((F - p) / ct.FPS, 0); L = np.where(F >= p, .42 + .58 * (1 - np.exp(-q / .95)), L) * g.uniform(.9, 1.05)
        L *= 1 + .05 * (_smooth(g.random(N), 3) - .5)
        if fate == "flutter":
            k = p + int(g.integers(20, 60))
            while k < min(off, N): _put(L, k, k + int(g.integers(1, 4)), g.uniform(.25, .6)); H.append(int(k)); k += int(g.integers(18, 110))
        if always: L = 1 + .03 * (_smooth(g.random(N), 5) - .5)
        if ev == "PALM": L = np.where(F >= on + 2, np.maximum(L, .52 + .08 * (_smooth(g.random(N), 3) - .5)), L); H[:] = [on, on + 2]      # director: two dark frames at most, then the trunk holds
    elif kind in ("bulb", "halogen"):
        tau, hot = (.14, 2650) if kind == "bulb" else (.20, 3000); hot = 3250 if always else hot + g.normal(0, 60); tau = .33 if ev == "CLOCK" else tau; fate = fate or ("dead" if chase and g.random() < .34 else "ok"); want = live.astype(float)
        if chase: i, n, st = chase; want *= (((F - on) // int(st) - int(i)) % int(n) == 0)
        a = 1 - math.exp(-1 / ct.FPS / tau); v = 1.0 if always else 0.0
        for k in range(N): v += (want[k] - v) * (a if want[k] > v else a * .8); L[k] = v
        heat = np.clip(L, 0, 1); L = heat ** 1.8 * g.uniform(.92, 1.05); H.append(on)
        tab = np.linspace(0, 1, 24); pal = np.array([kelvin(1750 + (hot - 1750) * u ** .6) for u in tab]); rgb = np.stack([np.interp(heat, tab, pal[:, i]) for i in range(3)], 1)
        if kind == "halogen": L *= 1 + .10 * np.exp(-np.maximum(T - .3, 0) / .5) * (T > .3)
    elif kind == "crt":
        fate = fate or "ok"; s = T; H.append(on)
        L = np.interp(s, [-1, 0, .02, .16, .20, .30, .55, 1.4, 60], [0, 0, .10, .12, .9, 1.18, .82, .92, .95]) * live; n = np.repeat(g.normal(0, .05, N), 2)[:N]; L *= 1 + n * (s > .3)
        rgb[:] = 1
        if always: L[:] = .95
    elif kind == "flash":                         # the photo booth: every event whose id starts with ev, one frame each and a short tail
        fate = fate or "ok"; L[:] = 0
        for e in (load_events() if ev.startswith("BOOTH") else []):
            if e["id"].startswith("BOOTH_FLASH"):
                for k, v in enumerate((1.0, .62, .15, .05, .02)): _put(L, e["frame"] + k, e["frame"] + k + 1, v)
                H.append(int(e["frame"]))
        live[:] = True; on, off = -1, 10**6; c.on, c.off = (H[0], H[-1]) if H else (1, 1); rgb[:] = norm([.86, .95, 1.25])
    elif kind == "led": fate = fate or "ok"; L[:] = live; H.append(on)
    else: raise ValueError(f"unknown lamp kind {kind}")
    if on > 0 and fate != "early": L = np.where(F >= on, L, 0); C = np.where(F >= on, C, 0)
    if key in ("TABLE_bulb", "GREY_pendant_bulb"): L = L * np.interp(F, [1, 220, 300], [30, 30, 1])      # from the opening it is a dot 55 m away, spread by the lens
    if ev == "CLOCK": L = L * CLOCK_LEVEL * np.interp(T, [0, 1.2, 12, 20], [.9, 1, 1, 1.7]) / 2 ** exposure_curve()      # the dial stays one stop under white while the exposure rides
    # ---- power cut
    if off <= N:
        after = F >= off + (int(g.integers(0, 2)) if kind == "tube" and not lead else 0); s = np.maximum((F - off) / ct.FPS, 0); last = L[max(off - 2, 0)] if off >= 2 else 0
        if kind in ("tube", "sign"):
            glow = last * (.10 * np.exp(-s / .10) + .035 * np.exp(-s / .55)); L = np.where(after, glow, L); C = np.where(after, C * np.exp(-s / .25), C)
            rgb = np.where(after[:, None], _mix(rgb, np.tile(norm([.55, 1.0, .72]), (N, 1)), s / .3), rgb)
        elif kind == "mercury": L = np.where(after, last * (.06 * np.exp(-s / .5)), L); rgb = np.where(after[:, None], norm([1, .45, .35]), rgb)
        elif kind == "crt": L = np.where(after, last * (.35 * np.exp(-s / .05) + .06 * np.exp(-s / .5)), L)
        elif kind in ("neon", "led"): L = np.where(after, 0, L)
    if fate == "dead": L = np.zeros(N); C = np.zeros(N); H = []
    if off <= N: L[max(off - 1, 0):] = np.where(L[max(off - 1, 0):] < .004, 0, L[max(off - 1, 0):])
    c.lit, c.rgb, c.cath, c.fate, c.hits = np.clip(L, 0, 40), np.clip(rgb, 0, 8), np.clip(C, 0, 1), fate, [h for h in H if h > 0]
    return c

def level(kind, ev, key, frame, **k):
    c = curve(kind, ev, key, **k); i = min(max(int(frame), 1), N) - 1; return float(c.lit[i]), tuple(float(v) for v in c.rgb[i])
def group(members):
    """mean of several curves: what a room light under a group of tubes gives. members = [Curve]"""
    c = Curve(); w = np.stack([m.lit for m in members]); c.lit = w.mean(0); s = np.maximum(w.sum(0), 1e-6)[:, None]
    c.rgb = np.where(s > 1e-5, sum(m.lit[:, None] * m.rgb for m in members) / s, members[0].rgb); c.cath = np.mean([m.cath for m in members], 0)
    c.fate, c.hits, c.on, c.off = "group", sorted(h for m in members for h in m.hits), members[0].on, members[0].off; return c
def virtual(ev, n=7, kind="tube"): return group([curve(kind, ev, f"virtual{i}") for i in range(n)])

# ------------------------------------------------------------ exposure ride (EV, added to the view exposure)
def look(): return ct.load("look.json") or {}
def exposure_curve():
    """1440 EV values from common/look.json"""
    k = np.array(look().get("exposure", [[0, 0]]), float); from_s = (F - 1) / ct.FPS
    v = np.interp(from_s, k[:, 0], k[:, 1]); return _smooth(v, 19)

if bpy:
    def _key(idb, path, vals, index=0, tol=.0015):
        """dense values -> minimal linear keys, any frame alone is exact"""
        if not idb.animation_data: idb.animation_data_create()
        act = idb.animation_data.action
        if act is None: act = bpy.data.actions.new("LIGHT_" + idb.name[:50]); idb.animation_data.action = act
        fc = act.fcurve_ensure_for_datablock(idb, path, index=index); v = np.asarray(vals, float); keep = [0]; tol = max(tol * max(np.ptp(v), 1e-9), 1e-9)
        if np.ptp(v) > 1e-9:
            i = 0
            while i < N - 1:              # longest straight run that stays within tol
                j = i + 1; step = 1
                def ok(b): x = np.arange(i, b + 1); return np.abs(v[i:b + 1] - (v[i] + (v[b] - v[i]) * (x - i) / (b - i))).max() <= tol
                while j + step < N and ok(j + step): j += step; step *= 2
                while step > 0:
                    if j + step < N and ok(j + step): j += step
                    step //= 2
                keep.append(j); i = j
        kp = fc.keyframe_points; kp.clear(); kp.add(len(keep)); co = np.empty(2 * len(keep)); co[0::2] = np.array(keep) + 1; co[1::2] = v[keep]
        kp.foreach_set("co", co); kp.foreach_set("interpolation", [1] * len(keep)); fc.update(); return fc
    GAIN = dict(neon=.60, tube=2.0)      # camera-visible trim per kind, so the colour survives AgX
    def key_object(ob, c, gain=None):
        gain = GAIN.get(c.kind, 1.0) if gain is None else gain
        ob["lit"] = 1.0; ob["lit_rgb"] = [1.0, 1.0, 1.0]; ob["cath"] = 0.0; _key(ob, '["lit"]', c.lit * gain)
        for i in range(3): _key(ob, '["lit_rgb"]', c.rgb[:, i], i)
        if c.cath.max() > 0: _key(ob, '["cath"]', c.cath)
    def key_light(ob, c, watts, base=(1, 1, 1), tol=.0015):
        """energy and colour of a real lamp"""
        d = ob.data
        if d.users > 1: d = ob.data = d.copy()
        _key(d, "energy", c.lit * watts, tol=tol)
        for i in range(3): _key(d, "color", c.rgb[:, i] * base[i], i)
    def tagged(scene=None): return [o for o in (scene or bpy.context.scene).objects if "ct_kind" in o and o.type != "LIGHT"]
    def curve_of(ob):
        k = ob["ct_kind"]; ch = tuple(ob["ct_chase"]) if "ct_chase" in ob else None; c = curve(k, ob["ct_ev"], ob.name, fate=ob.get("ct_fate") or FATE.get(ob.name), chase=ch, lead=bool(ob.get("ct_lead", 0))); c.lit = c.lit * LEVEL.get(ob.name, 1.0); return over_time(c, ob.name, ob["ct_ev"])

    def _vis_group():
        """0 for diffuse and volume rays: the room gets its light from lamps, the glowing thing itself is only for the eye and for reflections"""
        g = bpy.data.node_groups.get("LIGHT_vis")
        if g: return g
        g = bpy.data.node_groups.new("LIGHT_vis", "ShaderNodeTree"); g.interface.new_socket("In", in_out="INPUT", socket_type="NodeSocketFloat"); g.interface.new_socket("Out", in_out="OUTPUT", socket_type="NodeSocketFloat")
        i, o = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput"); lp = g.nodes.new("ShaderNodeLightPath"); s = g.nodes.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.inputs[0].default_value = 1; s.use_clamp = True
        m = g.nodes.new("ShaderNodeMath"); m.operation = "MULTIPLY"; g.links.new(lp.outputs["Is Diffuse Ray"], s.inputs[1]); g.links.new(i.outputs[0], m.inputs[0]); g.links.new(s.outputs[0], m.inputs[1]); g.links.new(m.outputs[0], o.inputs[0]); return g
    def patch_material(mat):
        """emissive surfaces of tagged objects: seen by camera and reflections, not sampled as lights"""
        if mat is None or mat.get("light_patched") or not mat.node_tree: return
        nt = mat.node_tree; grp = _vis_group()
        for n in list(nt.nodes):
            s = n.inputs.get("Strength") if n.type == "EMISSION" else n.inputs.get("Emission Strength") if n.type == "BSDF_PRINCIPLED" else None
            if s is None or (not s.is_linked and s.default_value == 0): continue
            v = nt.nodes.new("ShaderNodeGroup"); v.node_tree = grp
            if s.is_linked: l = s.links[0]; nt.links.new(l.from_socket, v.inputs[0])
            else: v.inputs[0].default_value = s.default_value
            nt.links.new(v.outputs[0], s)
        mat.cycles.emission_sampling = "NONE"; mat["light_patched"] = 1

    def apply(scene=None, report=True):
        """key everything that is tagged. Returns a summary and writes common/lamps.json (for the sound seats)"""
        import rig
        return rig.apply(scene or bpy.context.scene, report)

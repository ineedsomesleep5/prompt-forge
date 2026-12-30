"""ERUPTION: heavy wet snow and slush torn out of the ground, sheets, ropes and lumps, caught in the air.  Owner: WORLD.  Solid part only; soft powder = beats/B4.py powder().
    import eruption as ER   (or S.load(P('core','eruption.py')))
    ER.throw(S, coll, 'big0', (x, y), t0, size=1.)                      the man's impact: main direction (-.62,-.18,.76) built in, ~1.2 m high
    ER.throw(S, coll, 'foot0', (x, y), t0, heading=deg, size=1.)        foot0-2: plume ~.6 m, thrown towards heading (0 = +X) and up;  tall0: narrow, 1.2 m
t0 = world second of the impact (path.tw). It grows with path.tw as thrown things do (fast, then air drag) and is as built REF s after t0. One still mesh per throw: costs nothing."""
import bpy, math
from mathutils import Vector
REF, DRAG = .125, 5.
def grow(t): return 0. if t <= 0 else (1 - math.exp(-DRAG * t)) / (1 - math.exp(-DRAG * REF))
def throw(S, coll, kind, at, t0, heading=0., size=1., rng=(236, 520), z=None, tilt=0., roll=0., name=None):
    if not S.needs(*rng): return None
    a = S.asset("publish/CLODS_HERO.blend", "CLE_" + kind); src = a.objects[0]; o = bpy.data.objects.new(name or f"WORLD_ERUPT_{kind}_{at[0]:.1f}_{at[1]:.1f}", src.data); coll.objects.link(o)
    o.location = (at[0], at[1], (float(S.ground_z(at[0], at[1])) if z is None else z)); o.rotation_euler = (math.radians(roll), math.radians(tilt), math.radians(heading)); o["nolod"] = True; o.cycles.use_motion_blur = False
    S.bake(o, "scale", lambda f: (size * max(.02, grow(S.tw(f) - t0)),) * 3, 4); S.show([o], *rng); return o
# place, world seconds between impact and tw(385), heading, size, kind: the hard feet and falls of B4 (CAM's list in beats/B4.py: same places, same moments)
FEET = [((29.1, 3.0), .130, 162, 1.05, "foot1"), ((27.5, -1.75), .120, -55, .90, "foot2"), ((33.25, -1.25), .120, 165, .80, "foot0"), ((41.0, -1.65), .160, -100, .95, "foot2"), ((43.1, 1.45), .150, 10, 1.15, "foot1"), ((37.9, .62), .120, 125, .62, "foot2"), ((38.1, -.66), .105, -125, .62, "foot0"),
        ((36.7, -1.45), .200, -80, .80, "tall0"), ((33.6, 1.45), .200, 95, .72, "tall0"), ((42.4, 1.25), .200, 70, .80, "tall0")]
def build(S, coll, loc, direction, t0, feet=True):
    """the kicked man's crown (direction is built in, a different one only turns it) + a plume at every hard foot"""
    h = math.degrees(math.atan2(direction[1], direction[0]) - math.atan2(-.18, -.62)); out = [throw(S, coll, "big0", loc[:2], t0, h, 1.12)]
    if feet: T = S.tw(385); out += [throw(S, coll, k, at, T - dt, hd, sz) for at, dt, hd, sz, k in FEET]
    out = [o for o in out if o]; print("ERUPTION", len(out)); return out

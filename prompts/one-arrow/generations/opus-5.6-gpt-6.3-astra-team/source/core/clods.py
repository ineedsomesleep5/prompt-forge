"""CLODS: mud, slush and snow thrown up by feet and falls, hanging in the air.  Owner: WORLD.
    import clods;  clods.throw(S, 'kick0', 'slush', (x, y), heading_deg, size=1., f=385, rng=(313, 432))
shape: kick0 .42 m  kick1 .6 m  kick2 low wide  splash0 all round .55 m  splash1 long .75 m  sheet0 broad .7 m (thrown towards heading, 0 = +X);  stuff: mud slush snow.
f = the film frame where it looks as built; it flies on slowly with path.tw (spreads, rises, sinks). rng = frames in which it exists in the picture. Cheap: instances."""
import math
from mathutils import Euler
SPREAD = 4.5                    # 1/s: how fast the cloud opens on the world clock
def throw(S, shape, stuff, at, heading=0., size=1., f=385, rng=(1, 864), tilt=0., z=None, name=None):
    if not S.needs(*rng): return None
    a = S.asset("publish/CLODS.blend", f"CL_{shape}_{stuff}"); zz = S.ground_z(at[0], at[1]) if z is None else z; o = S.inst(a, (at[0], at[1], zz), Euler((0, math.radians(tilt), math.radians(heading))), size, name or f"CLOD_{shape}_{at[0]:.1f}_{at[1]:.1f}"); t0 = S.tw(f)
    def sc(g): u = min(1.2, 1 + max(-.9, (S.tw(g) - t0) * SPREAD)); return (size * max(.05, u),) * 3
    S.bake(o, "scale", sc); S.show([o], *rng); return o
def lump(S, i, stuff, at, size, rot=(0, 0, 0)):
    a = S.asset("publish/CLODS.blend", "CL_lumps"); return a

"""CLOSING TIME shared numbers and helpers. Works in Blender and in plain Python.

    import sys; sys.path.insert(0, r"{{FOLDER}}/common")
    import ct

Metres. Z up. X = along the camera's travel, +Y = left, -Y = right. 24 fps, film frame = round(s*24)+1, frames 1-1440.
Edited only by the orchestrator and CAMERA. Never copy a number out of this file: import it."""
import json, math, os
try:
    import bpy
    from mathutils import Vector, Matrix, Quaternion
except ImportError:
    bpy = None
import numpy as np

ROOT = r"{{FOLDER}}"
COMMON = ROOT + "/common"
FPS, F_START, F_END = 24, 1, 1440
RES = (1920, 1080)

def f(t):
    """film seconds -> frame"""
    return int(round(t * FPS)) + 1
def t(frame):
    """frame -> film seconds"""
    return (frame - 1) / FPS

# ------------------------------------------------------------ building
Z0, Z1 = 0.0, 4.8                 # finished floors: ground, upper (galleries and food court)
SOFFIT = 4.2                      # underside of the drop ceiling below the galleries
CEIL = 9.4                        # drop ceiling over concourse and upper galleries
# centre court: octagon, flat to flat 18 m, two storeys open
COURT_C = (-1.5, 0.0); COURT_AP = 9.0          # apothem at the ground floor walls. X -10.5 .. 7.5
COURT_VOID_AP = 6.4                             # inner edge of the upper ring gallery
SKY_BASE_AP, SKY_BASE_Z, SKY_APEX_Z = 5.8, 9.6, 13.0    # octagonal pyramid skylight over COURT_C
# concourse
CONC_X = (7.5, 41.5)
STORE_Y = 6.0                     # ground storefront faces at y = +-6.0
VOID_Y = 3.6                      # gallery edges / railings at y = +-3.6
UPPER_Y = 7.0                     # upper storefront faces at y = +-7.0 (gallery 3.4 m wide)
STORE_DEPTH = 7.0
# west wing behind the clock, dead end with the department store front (seen far away in the hero wide)
WEST_X = (-20.5, -10.5); ANCHOR_X = -20.5
# escalators: 30 degrees
ESC_X0, ESC_X1 = 29.5, 39.8       # lower and upper comb
ESC_FLAT = 1.0                    # flat step run at each end; incline from X 30.5 to 38.81
ESC_Y_UP, ESC_Y_DOWN = -0.85, 0.85
ESC_STEP_W, ESC_SPEED = 1.0, 0.5
LANDING_X = (39.8, 41.5)
# food court, floor Z1
FOOD_X = (41.5, 65.5); FOOD_Y = 12.0           # counter fronts at y = +-12 (and X 65.5); kitchens 3 m deep behind them
FOOD_OPEN_Y, FOOD_OPEN_Z = 7.0, 9.4            # opening to the mall in the wall at X 41.5
FOOD_ROOF_Z = (9.8, 12.8)                       # sloped glass roof: z at X 41.5 and at X 65.5
AISLE = dict(x=(41.5, 50.6), y=(-2.4, 0.2))    # no tables here: the last shot looks along it

# ------------------------------------------------------------ hero positions
CLOCK = (0.0, 0.0, 3.40); CLOCK_HALF = 0.42; DIAL_R = 0.375      # head centre; dial planes at +-0.42; hero dial faces -X
FOUNTAIN = (4.1, 2.8); FOUNTAIN_R = 1.6        # dry, stepped, rim 0.45 high, skin of rainwater in the bowl
TREE = (1.9, -4.5); TREE_PLANTER_R = 1.25      # the living tree, about 6 m, reaches for the hole in the skylight
PALMS = [(-6.6, 4.4), (-6.8, -4.2), (6.0, 5.6), (6.3, -5.4), (36.6, 4.9), (35.5, -4.7)]     # dead palms, planter radius 0.7
DIRECTORY = (6.7, -3.3)
BENCHES = [(-2.4, 5.6, 90), (3.8, -6.6, 0), (16.9, -4.7, 0), (20.5, 4.7, 0)]     # x, y, yaw deg. The last two stand under the galleries, clear of the camera
ROCKET = (27.0, 4.5)
PHOTOBOOTH = (33.2, 4.95)                       # opening with its curtain faces -Y, toward the escalator. Fires four flashes as we ride past
SECURITY_CAM = (15.4, -3.75, 4.05)
EXIT_SIGNS = [(41.35, 5.6, 7.6), (-10.4, -3.0, 3.6)]     # never went out
TABLE = (51.5, -1.2, Z1 + 0.74)                # hero tabletop centre
CUP = (51.5, -1.2, Z1 + 0.74)                  # cup foot
PENDANT = (51.28, -1.2, 6.75)                  # bulb centre, 22 cm behind the cup. ON FROM FRAME 1. Sight line from the opening camera must stay free
PALM = (45.6, 2.9)                             # neon palm, 3.4 m tall
MOON_DIR = (-0.55, 0.35, 0.76)                 # from the scene toward the moon

# ground floor stores: name, side (+1 left, -1 right), x0, x1
STORES = {
    "RECORD":  ("GROOVE ORBIT",        -1,  8.9, 15.3),
    "JEWEL":   ("HOLLIS JEWELERS",     -1, 15.8, 18.0),
    "FASHION": ("MARLOWE & VINE",      -1, 18.4, 24.4),
    "SHOES":   ("SOLE PARADE",         -1, 24.9, 29.3),
    "PRETZEL": ("KNOT HUT",            +1,  8.6, 11.4),
    "TV":      ("VIDEO LAGOON",        +1, 12.0, 19.0),
    "TRAVEL":  ("FARAWAY TRAVEL",      +1, 19.4, 21.6),
    "ARCADE":  ("COSMIC QUARTER",      +1, 22.0, 29.0),
}
UPPER_STORES = {      # z floor Z1, faces y = +-UPPER_Y
    "TOYS": ("TUMBLEWICK TOYS", +1, 8.0, 14.5), "OPTIC": ("SECOND LOOK OPTICAL", +1, 15.0, 20.0), "BOOKS": ("PAGE & LANTERN", +1, 20.5, 28.0), "TAILOR": ("STITCH IN TIME", +1, 28.5, 34.0),
    "DRUG": ("BRANDT DRUG", -1, 8.0, 15.5), "LUGGAGE": ("TRUNK SONG", -1, 16.0, 21.5), "PHOTO": ("ONE HOUR FOTO", -1, 22.0, 26.5), "KITCHEN": ("COPPER WHISK", -1, 27.0, 34.0)}
ANCHOR = "HALLORAN'S"

# puddles: id, centre x, y, half length x, half width y. DECAY owns outline and look; positions carry reflections
PUDDLES = [("P1", 5.4, -1.0, 2.6, 1.7), ("P2", 10.9, -2.9, 1.7, 1.3), ("P3", 15.6, 2.3, 2.6, 1.5), ("P4", 20.2, -2.4, 2.0, 1.1),
           ("P5", 25.4, 2.4, 2.2, 1.2), ("P6", 18.6, -0.1, 8.0, 0.8), ("P7", 47.2, -1.3, 1.5, 0.7), ("P0", -4.6, 0.8, 1.6, 1.3)]

# ------------------------------------------------------------ light banks and power
# id: (x centre, strike second, death second). A bank = every tube, soffit light and gallery light in its bay
BANKS = {"WEST": (-15.5, 7.5, 52.0), "COURT": (-1.5, 7.0, 52.5), "B1": (9.5, 6.5, 53.0), "B2": (13.5, 6.0, 53.5), "B3": (17.5, 5.5, 54.0),
         "B4": (21.5, 5.0, 54.5), "B5": (25.5, 4.5, 55.0), "ESC": (33.5, 4.0, 55.5), "F1": (44.5, 36.4, 56.0), "F2": (50.5, 39.6, 56.5), "F3": (57.0, 42.0, 56.5)}
BAR_Z = 9.1             # each concourse bank has a tube bar across the void at this height, y -3.3..3.3
def bank_at(x):
    """bank that feeds things at this x: shops and signs die with it"""
    return min(BANKS, key=lambda b: abs(BANKS[b][0] - x))
CONTACTOR, CONTACTOR2 = 1.4, 35.2       # mains; food court circuit
TICKS = [2.0, 3.0, 4.0]                 # then every whole second to 59.0; the clock stops for good after 59.0
MUSIC = (8.0, 55.0, 57.0)               # drags up, starts to sag, silent
VENTS_ON = 9.0
BEATS = dict(strike=(4, 8), court=(8, 11.5), record=(11.5, 14.5), tv=(14.5, 17.5), fashion=(17.5, 20), arcade=(20, 24), escalator=(24, 31),
             hero=(31, 35), food=(35, 45), table=(45, 52), shutdown=(52, 56.5), last=(56.5, 60))
KEY_FRAMES = [f(s) for s in (0, 4.6, 7.5, 13, 16, 19, 22, 33, 56)]

def clock_time(frame):
    """(h, m, s) shown by the clock at this film frame, whole seconds"""
    s = t(frame); n = 57 if s < 2 else 58 if s < 3 else 59 if s < 4 else 60 + int(min(s, 59.0) - 4)
    return (8, 59, n) if n < 60 else (9, 0, n - 60)

# ------------------------------------------------------------ rough camera, until common/camera.json exists
# t, x, y, z,  target x, y, z,  lens, focus distance (0 = to target)
CAM_KEYS = [
    (0.0,  -1.16, 0.60, 3.46,   0.00, 0.26, 3.47, 35, 0.80), (3.9, -1.22, 0.62, 3.46,   0.00, 0.30, 3.47, 35, 0.80),
    (5.2,  -2.00, 0.75, 3.48,   6.0, 0.25, 3.35, 28, 9.0),   (6.8, -3.00, 0.30, 3.40,  10.0, -0.10, 2.7, 25, 11.0),
    (8.3,  -1.10, -1.60, 2.75,  8.0, 0.40, 1.6, 25, 8.0),    (9.8,  2.10, -1.35, 1.75,  7.5, 1.3, 1.1, 25, 4.5),
    (11.5,  6.60, -0.30, 1.55, 11.6, -3.6, 1.6, 26, 6.0),    (13.1, 8.90, 0.20, 1.55,  12.4, -6.0, 1.75, 27, 0),
    (14.6, 11.1, -0.70, 1.55,  15.6, 1.0, 1.7, 27, 0),       (16.1, 13.2, -0.70, 1.5,  16.3, 6.4, 1.6, 27, 0),
    (17.6, 15.6, 0.20, 1.55,   20.0, -2.0, 1.6, 27, 0),      (19.0, 17.9, 0.30, 1.55,  21.2, -6.2, 1.55, 28, 0),
    (20.5, 20.0, -0.50, 1.55,  24.2, 2.2, 1.6, 27, 0),       (22.1, 22.2, -0.90, 1.5,  25.3, 5.6, 1.55, 27, 0),
    (24.0, 25.6, -1.20, 1.45,  29.8, -0.7, 0.5, 26, 0),      (26.0, 29.3, -0.95, 1.75, 33.5, -0.7, 2.2, 25, 0),
    (28.5, 33.6, -0.60, 3.90,  35.2, 3.4, 4.6, 24, 6.0),     (30.8, 37.7, -0.20, 6.15, 28.0, 0.6, 4.1, 24, 14.0),
    (32.0, 38.5, -0.05, 6.50,  10.0, 0.0, 3.1, 25, 20.0),    (34.6, 39.3, 0.00, 6.55,  10.0, 0.0, 3.1, 25, 20.0),
    (36.6, 40.8, -0.60, 6.45,  42.0, 5.0, 6.3, 24, 5.5),     (38.6, 43.0, -0.90, 6.2,  47.5, 3.4, 6.4, 24, 5.5),
    (41.5, 46.8, 0.70, 5.75,   53.0, 2.4, 5.75, 25, 3.0),    (44.5, 51.2, 2.20, 5.62,  56.5, -1.5, 5.8, 26, 3.0),
    (47.0, 54.1, 1.10, 5.70,   51.9, -1.9, 5.65, 28, 0),     (49.5, 53.9, -0.95, 5.85, 51.5, -1.2, 5.62, 32, 0),
    (52.0, 52.55, -1.12, 5.80, 51.5, -1.2, 5.645, 36, 0),    (57.0, 51.86, -1.17, 5.715, 51.45, -1.2, 5.655, 36, 0.33), (60.0, 51.84, -1.17, 5.712, 51.45, -1.2, 5.655, 36, 0.32)]
def cam_rough(frame):
    """position, target, lens, focus from CAM_KEYS (Hermite with finite-difference tangents)"""
    K = np.array(CAM_KEYS, float); T = K[:, 0]; V = K[:, 1:].copy(); s = min(max(t(frame), T[0]), T[-1])
    d = V[:, 7] == 0; V[d, 7] = np.linalg.norm(V[d, 3:6] - V[d, 0:3], axis=1)
    m = np.zeros_like(V); m[1:-1] = (V[2:] - V[:-2]) / (T[2:] - T[:-2])[:, None]
    i = int(min(np.searchsorted(T, s, "right") - 1, len(T) - 2)); h = T[i + 1] - T[i]; u = (s - T[i]) / h
    v = (2*u**3 - 3*u**2 + 1) * V[i] + (u**3 - 2*u**2 + u) * h * m[i] + (3*u**2 - 2*u**3) * V[i + 1] + (u**3 - u**2) * h * m[i + 1]
    return v[0:3], v[3:6], float(v[6]), float(max(v[7], 0.1))

# ------------------------------------------------------------ files
def load(name):
    p = f"{COMMON}/{name}"
    return json.load(open(p, encoding="utf8")) if os.path.exists(p) else None
def events(**match):
    """events from common/events.json, e.g. ct.events(type='tick')"""
    ev = load("events.json") or []
    ev = ev["events"] if isinstance(ev, dict) else ev
    return [e for e in ev if all(e.get(k) == v for k, v in match.items())]
def out(seat, name):
    d = f"{ROOT}/seats/{seat}/out"; os.makedirs(d, exist_ok=True); return f"{d}/{name}"

if bpy:
    def reset():
        """empty scene with film settings"""
        bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
        s.frame_start, s.frame_end, s.render.fps = F_START, F_END, FPS; s.unit_settings.system = "METRIC"
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = RES[0], RES[1], 100
        s.render.engine = "CYCLES"; s.view_settings.view_transform = "AgX"; return s
    def coll(name, parent=None):
        """get or make a collection under parent (default: scene root)"""
        c = bpy.data.collections.get(name)
        if c is None:
            c = bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c)
        return c
    def save(seat, name):
        """atomic save to seats/<SEAT>/out/<name>"""
        p = out(seat, name); tmp = p[:-6] + ".tmp.blend"; bpy.ops.wm.save_as_mainfile(filepath=tmp, compress=False, copy=True); os.replace(tmp, p); print("SAVED", p); return p
    def append(path, name, link=False):
        """bring one collection from a file into this scene"""
        with bpy.data.libraries.load(path, link=link) as (src, dst):
            if name not in src.collections: raise KeyError(f"{name} not in {path}: {list(src.collections)[:20]}")
            dst.collections = [name]
        c = dst.collections[0]; bpy.context.scene.collection.children.link(c); return c
    def film_camera(scene=None, fstop=2.8, step=2):
        """the film camera, keyed over the whole film: common/camera.json if it exists, otherwise the rough path"""
        s = scene or bpy.context.scene; cd = bpy.data.cameras.new("CAM_film"); ob = bpy.data.objects.new("CAM_film", cd); s.collection.objects.link(ob); s.camera = ob
        ob.rotation_mode = "QUATERNION"; cd.sensor_width = 36; cd.clip_start, cd.clip_end = 0.02, 500; cd.dof.use_dof = True
        cam = load("camera.json"); prev = None
        rows = cam["frames"] if cam else None
        for fr in ([r["f"] for r in rows] if rows else range(F_START, F_END + 1, step)):
            if rows:
                r = rows[fr - rows[0]["f"]]; pos, q, lens, foc, fs = Vector(r["pos"]), Quaternion(r["quat"]), r["lens"], r["focus"], r.get("fstop", fstop)
            else:
                p, g, lens, foc = cam_rough(fr); pos = Vector(p); q = (Vector(g) - pos).to_track_quat("-Z", "Y"); fs = fstop
            if prev and prev.dot(q) < 0: q.negate()
            prev = q.copy(); ob.location, ob.rotation_quaternion = pos, q; cd.lens, cd.dof.focus_distance, cd.dof.aperture_fstop = lens, foc, fs
            ob.keyframe_insert("location", frame=fr); ob.keyframe_insert("rotation_quaternion", frame=fr)
            for a in ("lens",): cd.keyframe_insert(a, frame=fr)
            cd.dof.keyframe_insert("focus_distance", frame=fr); cd.dof.keyframe_insert("aperture_fstop", frame=fr)
        return ob
    def tag_lamp(ob, ev, kind, power=1.0):
        """Mark an object as something that lights up. ev = event id, bank id or 'ALWAYS'. kind: tube, neon, crt, bulb, halogen, mercury, led, sign.
        Its emission strength must be multiplied by the object attribute 'lit' (see lit_node). LIGHT's power.py animates ob['lit']."""
        ob["ct_ev"], ob["ct_kind"], ob["ct_power"] = ev, kind, float(power); ob["lit"] = 1.0; return ob
    def lit_node(nt):
        """Attribute node that reads the object's 'lit' value (0..1.2). Multiply your emission strength by its Fac output."""
        n = nt.nodes.new("ShaderNodeAttribute"); n.attribute_type = "OBJECT"; n.attribute_name = "lit"; return n
    def box(name, x, y, z, col, mat=None):
        """axis-aligned box from ranges, for greyboxes"""
        X, Y, Z = sorted(x), sorted(y), sorted(z); v = [(a, b, c) for a in X for b in Y for c in Z]
        me = bpy.data.meshes.new(name); me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); ob = bpy.data.objects.new(name, me); col.objects.link(ob)
        if mat: me.materials.append(mat)
        return ob

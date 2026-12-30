"""CAM's camera for ONE ARROW: one move, film frames 1..864.   import cam;  cam.apply()  -> keyed Blender camera "CAM", frame range set.
cam.at(f) -> dict(loc, quat, lens, fstop, focus, t, dt, dir, right, up)  (f may be fractional; works without bpy)
cam.time(f) -> (t, dt): world clock seconds, world seconds per film frame (same as path.tw / path.rate/24)
cam.near(p, r=(1,864)) -> (smallest distance from camera to world point p over those frames, frame)   cam.size(p, radius) -> largest on-screen size in px of 1920 (for level of detail)
cam.project(p, f) -> (x 0..1 from left, y 0..1 from top, depth m)   Data: core/cams/FILM.json, made by work/CAM/bake.py."""
import json, os, math
_R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_c = {}
def data(shot="FILM"):
    if shot not in _c: _c[shot] = json.load(open(os.path.join(_R, "core", "cams", shot + ".json")))
    return _c[shot]
def _lerp(a, b, u): return [x + (y - x) * u for x, y in zip(a, b)] if isinstance(a, (list, tuple)) else a + (b - a) * u
def at(f, shot="FILM"):
    F = data(shot)["f"]; f = max(0., min(len(F) - 1., float(f))); i = min(int(f), len(F) - 2); u = f - i; a, b = F[i], F[i + 1]
    e = {k: _lerp(a[k], b[k], u) for k in ("loc", "quat", "lens", "fstop", "focus", "shutter", "t", "dt")}
    q = e["quat"]; n = math.sqrt(sum(v * v for v in q)); w, x, y, z = e["quat"] = [v / n for v in q]
    e["right"] = [1 - 2 * (y * y + z * z), 2 * (x * y + w * z), 2 * (x * z - w * y)]; e["up"] = [2 * (x * y - w * z), 1 - 2 * (x * x + z * z), 2 * (y * z + w * x)]
    e["dir"] = [-2 * (x * z + w * y), -2 * (y * z - w * x), -(1 - 2 * (x * x + y * y))]; return e
def time(f, shot="FILM"): e = at(f, shot); return e["t"], e["dt"]
def loc(f, shot="FILM"): return at(f, shot)["loc"]
def project(p, f):
    e = at(f); d = [a - b for a, b in zip(p, e["loc"])]; g = lambda v: sum(a * b for a, b in zip(d, v)); z = g(e["dir"]); k = e["lens"] / 36
    return (.5 + k * g(e["right"]) / z, .5 - k * 16 / 9 * g(e["up"]) / z, z) if abs(z) > 1e-9 else (9, 9, z)
def near(p, r=(1, 864), step=1): return min((math.dist(p, data()["f"][f]["loc"]), f) for f in range(r[0], r[1] + 1, step))
def size(p, radius, r=(1, 864), step=2):
    b = 0
    for f in range(r[0], r[1] + 1, step):
        x, y, z = project(p, f)
        if z > -radius: b = max(b, 1920 * 2 * radius * data()["f"][f]["lens"] / 36 / max(.05, z))
    return b
def apply(shot="FILM", scene=None, dof=True, name="CAM", step=1, f0=0, f1=None):
    """Make (or refill) the camera object `name` with one linear key per frame f0..f1 (all by default)."""
    import bpy
    s = scene or bpy.context.scene; d = data(shot); F = d["f"][f0:(f1 + 1 if f1 is not None else None)]
    ob = bpy.data.objects.get(name)
    if ob is None or ob.type != 'CAMERA': ob = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    if ob.name not in s.collection.all_objects: s.collection.objects.link(ob)
    c = ob.data; ob.animation_data_clear(); c.animation_data_clear()
    c.sensor_fit = 'HORIZONTAL'; c.sensor_width = d.get("sensor", 36); c.clip_start = 0.004; c.clip_end = 4000
    c.dof.use_dof = dof; ob.rotation_mode = 'QUATERNION'; ob.scale = (1, 1, 1)
    prefs = bpy.context.preferences.edit; old = prefs.keyframe_new_interpolation_type; prefs.keyframe_new_interpolation_type = 'LINEAR'
    for e in F:
        n = e["n"]; ob.location = e["loc"]; ob.rotation_quaternion = e["quat"]; c.lens = e["lens"]; c.dof.aperture_fstop = e["fstop"]; c.dof.focus_distance = e["focus"]
        ob.keyframe_insert("location", frame=n); ob.keyframe_insert("rotation_quaternion", frame=n)
        c.keyframe_insert("lens", frame=n); c.keyframe_insert("dof.aperture_fstop", frame=n); c.keyframe_insert("dof.focus_distance", frame=n)
    prefs.keyframe_new_interpolation_type = old
    s.camera = ob; s.frame_start = 1; s.frame_end = d["frames"]; s.render.fps = 24; s.render.motion_blur_shutter = d.get("shutter", 0.5); return ob

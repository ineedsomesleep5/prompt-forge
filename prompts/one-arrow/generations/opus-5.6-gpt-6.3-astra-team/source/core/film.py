"""ONE ARROW: build + render ANY frames of the film (1..864). Owner: ASM.  Frame numbers are film frames everywhere.

RENDER   venv/Scripts/python.exe tools/q.py gpu -- --python core/film.py -- --frames 1,40,600 --scale .5 --spp 32 --out stills/ME
  --frames 1,40,80 | --range 169-312 --step 4 (also makes mp4 + contact sheet)     --scale .5   --spp 32
  --crop x0,y0,x1,y1  (0..1 fractions or 1920x1080 pixels, y from the TOP)         --out stills/ME   --tag v2 (goes in the file name)
  --only B4,WORLD     load just these (camera and LOOK always come along; --without LOOK = plain stand-in light)      --without ARMY,FIRE
        names: WORLD (= world + snow), SNOW, ARMY, POSE (= fighters), FIRE, ARROW, LOOK, B1 .. B8
  --grade  run post/grade.py on the result     --exr  keep the linear EXR     --noblur  --nodof  --clay (grey, form check)     --stats  s per frame, VRAM, RAM, cost
  --profile  seconds per moving frame: frame_set | sync (~0.5 ms per INSTANCE with motion blur!) | samples, and without each module      --full  no automatic LOD      --save NAME  self-contained render/scenes/NAME.blend (alone = no render)
  --sec 1-170  build as if this whole section were rendered (seam tests)      --set k=v,k=v -> S.opt for your own experiments
  long run?  tools/q.py gpu --timeout 900 -- ...      Few frames far apart load everything at once: better one run per beat.

MODULES  core/world.py snow.py army.py fighters.py fire.py arrow.py, beats/B1.py .. B8.py, core/look.py (last).  Each has
    RANGE = (first, last)      film frames in which anything of it can be seen, also from far away or mirrored in steel
    def build(S): ...          and optional   def finish(S): ...   = runs after everybody has built
  A missing or crashing module only prints  !! WARN  and gets a grey stand-in. Beats without a file are simply empty.

S (what build gets)
  S.f0, S.f1, S.frames        frames being rendered.   S.needs(a, b) -> False = nothing of film frames a..b is rendered now: skip building that thing
  S.path                      core/path.py : S.path.tip(f) axis(f) spin(f) tw(f) ta(f) EV      S.tw(f), S.ta(f) short forms
  S.camera()                  the camera object;    S.cam_at(f) -> .loc .quat .M (4x4 world) .fwd .right .up .lens .fstop .focus .shutter   for ANY film frame, also outside the section
  S.lod(points, r=1)          closest camera distance over the WHOLE film in metres and pixels per metre there -> (dist, px)     same answer in every section
  S.window(points, r)         (first, last) film frame in which a point can be in the picture (widened) or near the lens: leave out what no frame shows
  S.asset(blend, coll)        loads a collection ONCE for the whole film, hidden;   S.inst(asset, loc, rot, scale, name) places a cheap instance of it (use this for copies)
  S.append(blend, coll)       a real, editable copy of a collection in the scene;   S.place(coll, loc, rot, scale) moves it as one (returns the empty)
  S.key(o, 'location', {1:(0,0,0), 40:(0,0,1)}, interp='LINEAR'|'BEZIER')
  S.bake(o, 'location', fn, step=1)      key o.location = fn(f) over the rendered frames (plus margin): the easy way to follow path / tw(f)
  S.clock(node_tree, 'tw'|'ta'|'f'|fn)   Value node that carries that clock, for shaders and geometry nodes (no drivers, no Python at render time)
  S.show(objs, a, b)          render these only in film frames a..b
  S.mat(name, color, rough, metal, emit)   S.box(name, lo, hi, mat, coll)   S.mesh(name, verts, faces, mat, coll)   S.objs(coll)   S.area(name, loc, target, size, power, color)
  S.ground_z(x, y)            WORLD's ground height (0 until it exists)          S.frost(objs, snow=.5, frost=.5, mud=.5)  WORLD's core/frost.py
  S.file('cache/ME/x.ply')     absolute path for anything read from disk (Import PLY / VDB nodes, mesh caches, images); the farm copies the file and makes the path relative when a scene is saved
  S.mod('army')               another module of ours, imported once              S.warn(text)     S.opt  S.scene
COST (measured): a MOVING instance 0.4 ms per frame, a still one nothing. A mesh that DEFORMS is rebuilt every frame (~0.25 s per million faces); a rigid one that only travels costs nothing. So: rivets and braid joined into
  rigid parts on bones, far crowds without a clock, no chain mail made of real links. Self made savings: still_blur() (slow things have no own motion blur before f815), lod.join_instances(), lod.fit().
SEAMS: what you build may depend on the frame, never on S.f0 / S.f1 (skipping with S.needs is fine). Fixed seeds only. Relative paths only."""
import re, bpy, os, sys, json, time, math, random, subprocess, traceback, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import shot as _shot
from shot import fcurves, load_py, Stats, scene_cost, commit_now, sheet_and_mp4, gpu_slot, fmt, W, H, PY, FFMPEG
N = 864
MODS = [("world", "WORLD"), ("snow", "WORLD"), ("army", "ARMY"), ("fighters", "POSE"), ("fire", "FIRE"), ("arrow", "ARROW")] + [(f"B{i}", f"B{i}") for i in range(1, 9)] + [("look", "LOOK")]
FILE = {m: (P("beats", m + ".py") if m[0] == "B" else P("core", m + ".py")) for m, _ in MODS}
WARNINGS = _shot.WARNINGS

class Film(_shot.Shot):
    id = "FILM"
    def __init__(S, frames, sec=None, opt=None):
        S.scene = bpy.context.scene; S.opt = opt or {}; S.cam = None; S._lib = {}; S._assets = {}; S.made = {}; S.cost = []; S.slow = 40; S.n = N; S.info = {}; S.shutter = .5
        S.frames = sorted(frames); S.sec = sec; S.f0, S.f1 = sec or (S.frames[0], S.frames[-1])
        S.path = load_py(P("core", "path.py"), "path"); S._lib["path"] = S.path; S._cams = None
        S.scene.frame_start, S.scene.frame_end = S.f0, S.f1; S.scene.render.fps = 24; S.scene.render.fps_base = 1
    def tw(S, f): return S.path.tw(f)
    def ta(S, f): return S.path.ta(f)
    def time(S, f): return S.path.tw(f), S.path.rate(f) / 24
    def needs(S, a, b, m=1): return any(a - m <= f <= b + m for f in S.frames) if not S.sec else (a - m <= S.f1 and b + m >= S.f0)
    def file(S, p):
        q = (p if os.path.isabs(p) else P(p)).replace("\\", "/")
        if not os.path.exists(q) and "#" not in q: S.warn(f"file missing: {q}")
        return q
    def mod(S, name): return S.load(FILE.get(name) or P("core", name + ".py"))
    # ---- camera
    def _cam_rows(S):
        if S._cams is None:
            S._cams = []
            try:
                d = json.load(open(P("core", "cams", "FILM.json"), encoding="utf-8")); S.shutter = d.get("shutter", .5); S._cams = sorted(d["f"], key=lambda e: e["n"])
            except FileNotFoundError: S.warn("core/cams/FILM.json missing, using ASM's stand-in flight")
            except Exception as e: S.warn(f"core/cams/FILM.json bad ({e!r}), using ASM's stand-in flight")
        return S._cams
    def cam_at(S, f):
        R = S._cam_rows()
        if R:
            f = max(R[0]["n"], min(R[-1]["n"], f)); i = min(max(0, int(f - R[0]["n"])), len(R) - 2); a, b = R[i], R[i + 1]; u = (f - a["n"]) / max(1e-6, b["n"] - a["n"])
            l = lambda k, d=None: a.get(k, d) + (b.get(k, d) - a.get(k, d)) * u
            loc = Vector(a["loc"]).lerp(Vector(b["loc"]), u); q = Quaternion(a["quat"]).slerp(Quaternion(b["quat"]), u); v = dict(lens=l("lens"), fstop=l("fstop", 4), focus=l("focus", 1), sensor=36, shutter=l("shutter", S.shutter))
        else: loc, q, v = S._standin_cam(f)
        M = Matrix.LocRotScale(loc, q, None); return types.SimpleNamespace(f=f, loc=loc, quat=q, M=M, right=M.col[0].xyz, up=M.col[1].xyz, fwd=-M.col[2].xyz, **v)
    def _standin_cam(S, f):
        t = Vector(S.path.tip(f)); ss = lambda a, b: (lambda u: u * u * (3 - 2 * u))(max(0, min(1, (f - a) / (b - a))))
        a = ss(60, 140); e = ss(690, 800); ang = math.radians(8 + 150 * a); r = .20 + .75 * a - .55 * e
        loc = t + Vector((math.cos(ang) * r, -math.sin(ang) * r * .6, .03 + .10 * a - .06 * e)); look = t + Vector((-.6 * (1 - a) + 2.2 * a - 1.9 * e, 0, 0))
        q = (look - loc).to_track_quat('-Z', 'Y'); return loc, q, dict(lens=50 - 24 * a + 30 * e, fstop=5.6, focus=max(.05, (t - loc).length), sensor=36, shutter=S.shutter)
    def camera(S, file=None):
        if S.cam: return S.cam
        cd = bpy.data.cameras.new("CAM"); o = bpy.data.objects.new("CAM", cd); S.scene.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; S.scene.camera = S.cam = o
        cd.sensor_width = 36; cd.sensor_fit = 'HORIZONTAL'; cd.clip_start = .001; cd.clip_end = 5000; cd.dof.use_dof = True; prev = None; rows = {k: [] for k in "loc quat lens fstop focus".split()}
        for f in S.span():
            c = S.cam_at(f); q = c.quat
            if prev and prev.dot(q) < 0: q = -q
            prev = q; [rows[k].append((f, v)) for k, v in (("loc", c.loc), ("quat", q), ("lens", c.lens), ("fstop", c.fstop), ("focus", c.focus))]
        for idb, p, k in ((o, "location", "loc"), (o, "rotation_quaternion", "quat"), (cd, "lens", "lens"), (cd, "dof.aperture_fstop", "fstop"), (cd, "dof.focus_distance", "focus")): S.key(idb, p, dict(rows[k]))
        S.scene.render.motion_blur_shutter = S.shutter; return o
    def lod(S, pts, r=0.):
        """pts = (n,3) world points (or one). -> (closest camera distance minus r in metres, biggest pixels per metre at 1080p) over the whole film; arrays for many points."""
        import numpy as np
        if not hasattr(S, "_lodc"): c = [S.cam_at(f) for f in range(1, 847, 2)]; S._lodc = (np.array([x.loc[:] for x in c], np.float32), np.array([x.fwd[:] for x in c], np.float32), np.array([x.lens for x in c], np.float32))
        p = np.atleast_2d(np.asarray(pts, np.float32)); C, F, L = S._lodc; D = np.empty(len(p), np.float32); X = np.empty(len(p), np.float32)
        for i in range(0, len(p), 4000):
            v = p[i:i + 4000, None] - C[None]; d = np.maximum(np.linalg.norm(v, axis=2) - r, .02); behind = (v * F[None]).sum(2) < -.3 - r; d = np.where(behind, d * 6, d)
            D[i:i + 4000] = d.min(1); X[i:i + 4000] = (L[None] / 36 * W / d).max(1)
        return (float(D[0]), float(X[0])) if np.ndim(pts) == 1 else (D, X)
    def window(S, pts, r=.6, margin=1.35, near=5.):
        """(first, last) film frame in which each point (radius r) is inside the widened picture or closer than `near` metres; (9999, -1) = never. Same answer in every section.
        Use it to leave out or hide what no frame can show (keep a margin for shadows and mirrors: B1's arrowhead mirrors +X)."""
        import numpy as np
        p = np.atleast_2d(np.asarray(pts, np.float32)); a = np.full(len(p), 9999); b = np.full(len(p), -1)
        for f in range(1, 847, 2):
            c = S.cam_at(f); v = p - np.array(c.loc[:], np.float32); z = v @ np.array(c.fwd[:], np.float32); x = np.abs(v @ np.array(c.right[:], np.float32)); y = np.abs(v @ np.array(c.up[:], np.float32)); k = 18 / c.lens * margin
            see = ((z > -r) & (x < np.maximum(z, 0) * k + r) & (y < np.maximum(z, 0) * k * .5625 + r)) | (np.linalg.norm(v, axis=1) < near); a[see] = np.minimum(a[see], f - 1); b[see] = f + 2
        return (int(a[0]), int(b[0])) if np.ndim(pts) == 1 else (a, b)
    # ---- keys and clocks
    def key(S, o, path, keys, interp='LINEAR', index=-1):
        """o = object, material, node tree, light ... or a part of one (shape key block, modifier, bone, node socket)"""
        head, _, prop = path.rpartition("."); tgt = o.path_resolve(head) if head else o; isid = isinstance(o, bpy.types.ID); idb = o if isid else o.id_data; full = path if isid else o.path_from_id(path)
        for f, v in sorted(keys.items()):
            if index >= 0: getattr(tgt, prop)[index] = v
            else: setattr(tgt, prop, v)
            o.keyframe_insert(path, index=index, frame=f)
        for fc in fcurves(idb):
            if fc.data_path == full and (index < 0 or fc.array_index == index):
                for k in fc.keyframe_points: k.interpolation = interp
    def span(S, step=1, m=2):
        """film frames to put keys on (rendered frames + margin); always on the same grid, so sections agree"""
        if S.sec or S.f1 - S.f0 < 400 or len(S.frames) > 200: a, b = S.f0 - m, S.f1 + m; return list(range((a - step) // step * step, b + step + 1, step))
        return sorted({g for f in S.frames for g in range((f - m - step) // step * step, f + m + step + 1, step)})
    def bake(S, o, path, fn, step=1, interp='LINEAR', index=-1): S.key(o, path, {f: fn(f) for f in S.span(step)}, interp, index)
    def clock(S, nt, what="tw", step=1):
        fn = what if callable(what) else {"tw": S.tw, "ta": S.ta, "f": float}[what]; n = nt.nodes.new("ShaderNodeValue"); n.label = n.name = f"clock_{what if isinstance(what, str) else 'fn'}"
        for f in S.span(step): n.outputs[0].default_value = fn(f); n.outputs[0].keyframe_insert("default_value", frame=f)
        for fc in fcurves(nt):
            if n.name in fc.data_path:
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        return n
    def show(S, objs, a, b):
        for o in S.objs(objs):
            if not S.needs(a, b): o.hide_render = True; continue
            if a <= S.f0 - 1 and b >= S.f1 + 1: continue
            S.key(o, "hide_render", {a - 1: True, a: False, b + 1: True}, 'CONSTANT')
    # ---- shared assets
    def asset(S, blend, collection=None):
        k = (blend, collection)
        if k not in S._assets:
            c = S.append(blend, collection)
            if c: S.scene.collection.children.unlink(c)
            S._assets[k] = c
        return S._assets[k]
    def inst(S, asset, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, name=None, parent=None):
        e = bpy.data.objects.new(name or f"I_{asset.name}", None); e.instance_type = 'COLLECTION'; e.instance_collection = asset; (parent or S.scene.collection).objects.link(e); e.location = loc; e.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
        if isinstance(rot, Matrix): rot = rot.to_quaternion()
        if isinstance(rot, Quaternion): e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = rot
        else: e.rotation_euler = rot
        return e
    def ground_z(S, x, y):
        try: return S.mod("world").ground_z(x, y)
        except Exception: return 0.
    def frost(S, objs, **k):
        try: return S.mod("frost").apply(S, S.objs(objs), **k)
        except Exception as e: S.warn(f"core/frost.py: {e!r}")
    # ---- modules
    def run(S, only=None, without=()):
        S.camera(); done = []
        for m, own in MODS:
            tag = {m.upper(), own}; standin = False
            if m == "look":
                if tag & set(without): S._fb_light(); continue
            elif (only and not tag & set(only)) or tag & set(without): continue
            t = time.time(); r0 = commit_now(); before = set(bpy.data.objects); p = FILE[m]
            if not os.path.exists(p):
                if m[0] == "B": continue
                S.warn(f"{os.path.relpath(p, ROOT)} missing, stand-in"); standin = True
            else:
                try:
                    for k in range(4):           # somebody may be writing the file right now
                        try: mod = S.load(p); break
                        except (SyntaxError, PermissionError):
                            S._lib.pop(p, None)
                            if k == 3: raise
                            time.sleep(1)
                    rg = getattr(mod, "RANGE", (1, N))
                    if not hasattr(mod, "build"): S.warn(f"{m}: no build(S) yet, stand-in"); standin = True
                    elif not S.needs(*rg): continue
                    else: S.cur = m; mod.build(S); done.append((m, mod))
                except Exception: S.warn(f"{m}.build() FAILED, stand-in"); traceback.print_exc(); sys.stderr.flush(); standin = True
            if standin:
                try: getattr(S, "_fb_" + {"look": "light"}.get(m, m), lambda: None)()
                except Exception: traceback.print_exc()
            new = [o for o in bpy.data.objects if o not in before]; S.made[m] = new
            for o in new: o["mod"] = m
            me = {o.data for o in new if o.type == 'MESH'}
            S.cost.append((m + ("*" if standin else ""), time.time() - t, commit_now() - r0, len(new), sum(len(x.polygons) for x in me) / 1e6))
        for m, mod in done:
            if hasattr(mod, "finish"):
                try: mod.finish(S)
                except Exception: S.warn(f"{m}.finish() FAILED"); traceback.print_exc()
        print("BUILD  " + "  ".join(f"{m} {t:.0f}s {g:.1f}GB {n}ob {f:.2f}Mf" for m, t, g, n, f in S.cost) + "    (* = stand-in)", flush=True)
        if S.scene.camera is not S.cam: S.warn("somebody replaced the camera; put back"); S.scene.camera = S.cam
    # ---- stand-ins
    def _fb_world(S): S.mesh("FB_ground", [(-200, -300, 0), (300, -300, 0), (300, 300, 0), (-200, 300, 0)], [(0, 1, 2, 3)], S.mat("FB_snow", (.55, .58, .62), .8))
    def _fb_fire(S):
        m = S.mat("FB_fire", (1, .33, .07), .5, 0, 9); d = S.mat("FB_dark", (.02, .02, .022), .9); r = random.Random(3)
        for i in range(26): y = r.uniform(-45, 45); x = r.uniform(125, 165); w = r.uniform(2, 6); h = r.uniform(5, 15); S.box("FB_fort", (x, y - w, 0), (x + 3, y + w, h), d); S.box("FB_flame", (x + 4, y - w * .7, h * .5), (x + 5, y + w * .7, h * r.uniform(1.1, 1.8)), m)
    def _fb_army(S):
        m = S.mat("FB_man", (.05, .05, .055), .6); r = random.Random(5); a = bpy.data.collections.new("FB_MAN"); S.box("m", (-.16, -.24, 0), (.16, .24, 1.45), m, a); S.box("h", (-.18, -.18, 1.45), (.18, .18, 1.72), m, a); S.box("s", (.2, .25, .1), (.225, .275, 3.6), m, a)
        for i in range(420):
            x, y = (r.uniform(3, 24), r.uniform(-9, 9)) if i < 90 else (r.uniform(-28, -4), r.uniform(-12, 12)) if i < 110 else (r.choice([r.uniform(3, 45), r.uniform(84, 112)]), r.uniform(-55, 55))
            if abs(y) < .55: y += math.copysign(.6, y)
            S.inst(a, (x, y, S.ground_z(x, y)), (0, r.uniform(-.06, .06), r.uniform(-.4, .4)), r.uniform(.94, 1.06), "FB_man")
    def _fb_fighters(S):
        for who, x, yaw in (("B", -.1, math.pi / 2), ("A", 80.15, -math.pi / 2)):
            c = append_collection("publish/BODY.blend", "BODY"); c.name = "FB_" + who; m = S.mat("FB_" + who, (.05, .05, .055) if who == "A" else (.22, .03, .02), .35)
            for o in c.all_objects:
                if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m)
                if o.type == 'ARMATURE': o.hide_render = True
            S.place(c, (x, 0, 0), (0, 0, yaw))
    def _fb_arrow(S):
        st = S.mat("FB_steel", (.6, .62, .65), .12, 1); wd = S.mat("FB_shaft", (.12, .06, .03), .4); n = 12; ring = lambda x, r: [(x, r * math.cos(i / n * math.tau), r * math.sin(i / n * math.tau)) for i in range(n)]
        sh = S.mesh("FB_shaft", ring(-.95, .0043) + ring(-.08, .0043), [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], wd); hd = S.mesh("FB_head", [(0, 0, 0), (-.05, .013, 0), (-.05, -.013, 0), (-.05, 0, .003), (-.05, 0, -.003), (-.085, 0, 0)], [(0, 1, 3), (0, 3, 2), (0, 2, 4), (0, 4, 1), (5, 3, 1), (5, 2, 3), (5, 4, 2), (5, 1, 4)], st)
        fe = S.mesh("FB_feathers", [q for k in range(3) for a in [k * math.tau / 3] for q in [(-.92, 0, 0), (-.77, 0, 0), (-.80, .022 * math.cos(a), .022 * math.sin(a)), (-.93, .022 * math.cos(a), .022 * math.sin(a))]], [(k * 4, k * 4 + 1, k * 4 + 2, k * 4 + 3) for k in range(3)], S.mat("FB_feather", (.3, .25, .2), .7))
        e = bpy.data.objects.new("FB_ARROW", None); S.scene.collection.objects.link(e); e.rotation_mode = 'QUATERNION'
        for o in (sh, hd, fe): o.parent = e
        S.bake(e, "location", S.path.tip); S.bake(e, "rotation_quaternion", lambda f: Vector(S.path.axis(f)).to_track_quat('X', 'Z') @ Quaternion((1, 0, 0), S.path.spin(f)))
    def _fb_light(S):
        w = bpy.data.worlds.new("FB_W"); S.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
        g = nt.nodes.new("ShaderNodeTexCoord"); s = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB"); m = nt.nodes.new("ShaderNodeMath"); m.operation = 'MULTIPLY_ADD'; m.inputs[1].default_value = -.35; nt.links.new(g.outputs["Generated"], s.inputs[0]); nt.links.new(s.outputs[2], m.inputs[0]); nt.links.new(s.outputs[0], m.inputs[2]); nt.links.new(m.outputs[0], r.inputs[0])
        r.color_ramp.elements[0].color = (.10, .14, .20, 1); r.color_ramp.elements[1].color = (.75, .55, .42, 1); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .7

# ---------------------------------------------------------------- render settings (ASM owns these numbers)
def settings(S, spp=32, scale=.5, blur=True, dof=True, final=False):
    s = S.scene; vt = (s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure, s.view_settings.gamma); _shot.settings(S, spp, scale, blur, dof, final)
    if S.made.get("look"): s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure, s.view_settings.gamma = vt      # LOOK decides
    s.render.motion_blur_shutter = S.shutter; s.cycles.transparent_max_bounces = 32
SLOWMODS = ("world", "snow", "army", "fighters", "fire")
def still_blur(S):
    """Before f815 the world runs 40-160x slower than life: what these modules move during one shutter is far below a pixel, so their OWN motion blur is switched off (the camera's blur stays).
    Cycles otherwise uploads one motion transform per moving instance and frame (0.4 ms each). obj['blur'] = 1 keeps it. Sections that reach real time (B8) keep all of it."""
    if S.f1 >= 815: return
    n = 0; real = S.f0 < 90; snow = re.compile(r"WORLD_snow|WF_near|FIRE_EMBERS")          # up to the release (f97) snow falls in real time
    for m in SLOWMODS:
        for o in S.made.get(m, []):
            try:
                if not o.get("blur") and not (real and snow.search(o.name)): o.cycles.use_motion_blur = False; n += 1
            except ReferenceError: pass
    print(f"BLUR own motion blur off for {n} slow objects", flush=True)
def profile(S, frame, scale=.35, spp=16, budget=55):
    """Seconds per moving frame (warm, like the farm): frame_set | render at 1 sample (= sync + BVH) | at spp. Then the same without each module."""
    s = S.scene; c = s.cycles; settings(S, spp, scale); c.use_adaptive_sampling = False; c.use_denoising = False; s.render.use_persistent_data = True; t0 = time.time(); ff = [frame]
    def one(n): c.samples = n; ff[0] += 1; t = time.perf_counter(); s.frame_set(ff[0]); a = time.perf_counter(); bpy.ops.render.render(write_still=False); return a - t, time.perf_counter() - a
    def go(name, first=1):
        for _ in range(first): one(1)
        a, b = one(1); _, d = one(spp); print(f"PROFILE   {name:22s} frame_set {a:5.2f}  sync {b:5.2f}  samples {d-b:5.2f}  = {a+d:5.2f} s", flush=True); return a + d
    t = time.perf_counter(); one(1); print(f"PROFILE   cold start {time.perf_counter()-t:.1f}s", flush=True); go("everything", 0)
    for m, obs in sorted(S.made.items(), key=lambda x: -len(x[1])):
        vis = [o for o in obs if not o.hide_render]
        if not vis or time.time() - t0 > budget: continue
        vp = [o for o in vis if not o.hide_viewport]
        for o in vis: o.hide_render = True
        for o in vp: o.hide_viewport = True
        go("without " + m)
        for o in vis: o.hide_render = False
        for o in vp: o.hide_viewport = False
    for nm, o, k, v in (("max bounces 4", c, "max_bounces", 4), ("transparent bounces 6", c, "transparent_max_bounces", 6), ("no motion blur", s.render, "use_motion_blur", False)):
        if time.time() - t0 < budget + 10: old = getattr(o, k); setattr(o, k, v); go(nm, 0); setattr(o, k, old)
def _freeze(src, seq=False):
    """Private copy of a file (or numbered sequence) in render/cache, named by content. Returns the path to use inside render/scenes or render/locked (both one level under render/)."""
    import hashlib, shutil, glob, re
    d, n = os.path.split(src); m = re.search(r"(\d+)(\.\w+)$", n) if seq else None; files = sorted(glob.glob(os.path.join(glob.escape(d), glob.escape(n[:m.start()]) + "*" + m.group(2)))) if m else [src]
    h = hashlib.md5("".join(f"{os.path.basename(f)}{os.path.getsize(f)}{os.path.getmtime(f)}" for f in files).encode() if seq else open(src, "rb").read()).hexdigest()[:16]; out = P("render", "cache", h); os.makedirs(out, exist_ok=True)
    for f in files:
        g = os.path.join(out, os.path.basename(f))
        if not os.path.exists(g): shutil.copyfile(f, g + f".{os.getpid()}"); os.replace(g + f".{os.getpid()}", g)
    return f"//../cache/{h}/{n}"
def _libfile(l):
    """Real file of a linked library. One that is linked from inside another library keeps a path relative to THAT file."""
    c = [bpy.path.abspath(l.filepath)] + ([os.path.join(os.path.dirname(_libfile(l.parent)), l.filepath.lstrip("/\\"))] if l.parent and l.filepath.startswith("//") else []) + [P("publish", os.path.basename(l.filepath.replace("\\", "/")))]
    f = next((os.path.normpath(q) for q in c if os.path.isfile(q)), None)
    if not f: raise FileNotFoundError(f"library {l.name}: {l.filepath}")
    return f
def save_scene(S, name):
    """render/scenes/NAME.blend: no links to publish/, images packed, every other file a private copy with a RELATIVE path."""
    broken = [w for w in dict.fromkeys(WARNINGS) if any(k in w for k in ("FAILED", "no build(S)", "missing"))]
    if broken and "force" not in S.opt: raise RuntimeError("NOT SAVED, a module failed (its owner must fix it; --set force=1 saves anyway): " + " | ".join(broken))
    t0 = time.time(); outside = lambda i: isinstance(i, bpy.types.Image) and i.source in ('FILE', 'SEQUENCE', 'TILED', 'MOVIE') and not i.packed_file or isinstance(i, (bpy.types.Volume, bpy.types.CacheFile)) or isinstance(i, bpy.types.Object) and any(m.type == 'MESH_CACHE' for m in i.modifiers)
    side = lambda i: isinstance(i, bpy.types.Image) and i.source == 'FILE' and i.filepath.startswith("//") and ".." not in i.filepath and os.path.exists(os.path.join(os.path.dirname(_libfile(i.library)), i.filepath[2:]) if i.library else bpy.path.abspath(i.filepath))      # picture in a folder beside the library: travels with it
    out_ = [i for i in bpy.data.user_map() if i.library and outside(i)]; loose = {i.library for i in out_ if not side(i)}; carry = {(i.library, i.filepath[2:].replace("\\", "/")) for i in out_ if i.library not in loose}      # loose = libraries that point to other files: everything in them becomes local (slow); all others stay linked to a private copy
    for _ in range(4):
        linked = [i for i in bpy.data.user_map() if i.library in loose] if loose else []
        if not linked: break
        for i in linked:
            try: i.make_local()
            except Exception: pass
    bad = [i.name for i in bpy.data.user_map() if i.library in loose] if loose else []
    if bad: raise RuntimeError(f"still linked, not saving: {bad[:8]}")
    keep = {i.library for i in bpy.data.user_map() if i.library}; keep |= {l.parent for l in keep if l.parent}
    for l in [l for l in bpy.data.libraries if l not in keep]: bpy.data.libraries.remove(l)
    bpy.data.orphans_purge(do_recursive=True); todo = []; back = []; gone = [i.name for i in bpy.data.user_map() if getattr(i, "is_missing", False) and i.users and not isinstance(i, bpy.types.Library)]
    if gone and "force" not in S.opt: raise RuntimeError(f"NOT SAVED, linked data that is not there (a published file points to a library in the wrong place): {gone[:10]}")
    for im in bpy.data.images:
        if not im.users or im.packed_file or im.source in ('GENERATED', 'VIEWER'): continue
        if im.source == 'FILE':
            try: im.pack()
            except Exception as e: S.warn(f"cannot pack {im.name}: {e}")
        else: todo.append((im, "filepath", im.source in ('SEQUENCE', 'TILED')))
    todo += [(m, "filepath", False) for o in bpy.data.objects for m in o.modifiers if m.type == 'MESH_CACHE'] + [(x, "filepath", x.is_sequence) for x in list(bpy.data.cache_files) + list(bpy.data.volumes)]
    sock = lambda k: (k, "default_value", False)
    for ng in bpy.data.node_groups:
        for n in ng.nodes:
            if n.type == 'INPUT_STRING': todo.append((n, "string", False))
            todo += [sock(k) for k in n.inputs if k.type == 'STRING' and not k.is_linked]
    for h, a, seq in todo:
        v = getattr(h, a, ""); isfile = a == "filepath"
        if not v or not (isfile or v.lower().endswith((".ply", ".obj", ".vdb", ".stl", ".abc", ".csv", ".txt"))): continue
        src = next((q for q in (bpy.path.abspath(v), P(v.lstrip("/"))) if os.path.exists(q)), None)
        if not src: S.warn(f"cache file missing: {v}"); continue
        back.append((h, a, v)); setattr(h, a, _freeze(src, seq))
    if keep:            # one folder for the whole set, so libraries that link each other still find each other
        import hashlib, shutil; src = {l: _libfile(l) for l in keep}; h = hashlib.md5(); [h.update(os.path.basename(f).encode() + hashlib.md5(open(f, "rb").read()).digest()) for f in sorted(src.values())]; more = sorted({(os.path.join(os.path.dirname(src.get(l) or _libfile(l)), r), r) for l, r in carry}); [h.update(r.encode() + open(f, "rb").read()) for f, r in more]; d = P("render", "cache", "lib_" + h.hexdigest()[:16], "publish"); os.makedirs(d, exist_ok=True)      # same folder name: files link each other as //../publish/x
        for f, r in more:
            g = os.path.join(d, r); os.makedirs(os.path.dirname(g), exist_ok=True)
            if not os.path.exists(g): shutil.copyfile(f, g + f".{os.getpid()}"); os.replace(g + f".{os.getpid()}", g)
        if len({os.path.basename(f) for f in src.values()}) < len(set(src.values())): raise RuntimeError("two linked files with the same name")
        for l, f in src.items():
            g = os.path.join(d, os.path.basename(f))
            if not os.path.exists(g): shutil.copyfile(f, g + f".{os.getpid()}"); os.replace(g + f".{os.getpid()}", g)
            back.append((l, "filepath", l.filepath)); l.filepath = f"//../cache/{os.path.basename(os.path.dirname(d))}/publish/{os.path.basename(f)}"
    out = P("render", "scenes", name + ".blend"); tmp = out[:-6] + f"_tmp{os.getpid()}.blend"; os.makedirs(os.path.dirname(out), exist_ok=True); s = S.scene; s["section"] = name; s["shutter"] = json.dumps({f: round(S.cam_at(f).shutter, 4) for f in range(S.f0, S.f1 + 1)}); s["warnings"] = json.dumps(WARNINGS)
    try: import movers; movers.store(s, name, S.f0, S.f1, json.loads(s["shutter"]))
    except Exception: S.warn("movers.store failed, blur as before"); traceback.print_exc()
    try: bpy.ops.wm.save_as_mainfile(filepath=tmp, compress=True, copy=True, relative_remap=False); os.replace(tmp, out)
    finally: [setattr(h, a, v) for h, a, v in back]
    late = [w for w in dict.fromkeys(WARNINGS) if "cache file missing" in w or "cannot pack" in w]
    if late: print("!! SAVED WITH HOLES: " + " | ".join(late))
    print(f"SAVED {out} ({os.path.getsize(out)/2**20:.0f} MB, {len(back)} outside files, {time.time()-t0:.0f}s)", flush=True)
FILL = ((120, 1.), (165, 0.), (486, 0.), (530, 1.))      # share of LOOK_MEN_FILL that falls on EVERYTHING (between the points: smooth)
def fill_fade(S):
    """LOOK_MEN_FILL (cold sky light meant for the duellists only) has an empty receiver list in the sections without duellists, and empty = Cycles lights everything. That is the approved look of f1-120 and f486-846,
    so the seams f115-120 and f481-486 jumped by 4 levels in blue. Here it leaves and comes back slowly instead."""
    o = bpy.data.objects.get("LOOK_MEN_FILL"); c = o and o.light_linking.receiver_collection
    if not c: return
    def w(f):
        if f <= FILL[0][0]: return FILL[0][1]
        for (a, p), (b, q) in zip(FILL, FILL[1:]):
            if a <= f <= b: t = (f - a) / (b - a); return p + (q - p) * t * t * (3 - 2 * t)
        return FILL[-1][1]
    W = {f: w(f) for f in range(S.f0, S.f1 + 1)}; l = o.data; e = l.energy
    if not len(c.all_objects):
        if min(W.values()) < 1: S.key(l, "energy", {f: e * v for f, v in W.items()}); print(f"FILL on everything fades {W[S.f0]:.2f} -> {W[S.f1]:.2f}", flush=True)
    elif max(W.values()) > 0:
        q = o.copy(); q.data = m = l.copy(); q.name = m.name = "LOOK_MEN_FILL_ALL"; S.scene.collection.objects.link(q); k = bpy.data.collections.new("LOOK_NOT_FIGHTERS"); k.children.link(c); k.collection_children[0].light_linking.link_state = 'EXCLUDE'; q.light_linking.receiver_collection = k
        S.key(m, "energy", {f: e * v for f, v in W.items()}); print(f"FILL second lamp on everything but the duellists fades {W[S.f0]:.2f} -> {W[S.f1]:.2f}", flush=True)
def build(frames, sec=None, opt=None, only=None, without=()):
    reset(); bpy.context.preferences.edit.use_global_undo = False; t = time.time(); S = Film(frames, sec, opt); S.run(only, without); fill_fade(S); print(f"BUILD total {time.time()-t:.1f}s", flush=True); return S
def rng(t): a, _, b = t.partition("-"); return int(a), int(b or a)
def main():
    import argparse
    a = argparse.ArgumentParser(); a.add_argument("--frames"); a.add_argument("--range"); a.add_argument("--step", type=int, default=4); a.add_argument("--sec"); a.add_argument("--only", default=""); a.add_argument("--without", default="")
    a.add_argument("--scale", type=float, default=.5); a.add_argument("--spp", type=int, default=32); a.add_argument("--crop"); a.add_argument("--out", default="stills/ASM"); a.add_argument("--tag", default=""); a.add_argument("--set", default=""); a.add_argument("--save", default="")
    for f in "grade exr stats noblur nodof clay final profile full".split(): a.add_argument("--" + f, action="store_true")
    a = a.parse_args(args()); opt = {}
    for kv in filter(None, a.set.split(",")):
        k, _, v = kv.partition("=")
        try: opt[k] = json.loads(v)
        except Exception: opt[k] = v
    if a.frames: frames = [int(x) for x in a.frames.split(",")]
    elif a.range: lo, hi = rng(a.range); frames = list(range(lo, hi + 1, a.step))
    elif a.save and a.sec: frames = []
    else: frames = [1]
    sec = rng(a.sec) if a.sec else rng(a.range) if a.range else None; names = lambda t: [x.strip().upper() for x in t.split(",") if x.strip()]
    S = build(frames or list(sec), sec or ((frames[0] - 1, frames[0] + 60) if a.profile else None), opt, names(a.only), names(a.without)); s = S.scene; settings(S, a.spp, a.scale, not a.noblur, not a.nodof, a.final)
    if not a.full:
        still_blur(S); import lod; s.frame_set(max(S.f0, min(S.f1, frames[0] if frames else S.f0)))
        try: lod.join_instances(list(s.objects), measure=a.stats or a.profile or bool(a.save)); lod.fit(S, list(s.objects), 1.0 if a.final or a.save or a.scale > .6 else .8 / a.scale)
        except Exception: S.warn("lod.fit failed, full detail kept"); traceback.print_exc()
    if a.scale < .6 and not (a.final or a.save or a.full): s.render.use_simplify = True; s.render.simplify_subdivision_render = 6; s.cycles.texture_limit_render = '2048' if a.scale < .4 else '4096'      # smaller tests, less memory for everybody
    if len(frames) == 1: s.render.use_persistent_data = False
    if a.clay: s.view_layers[0].material_override = S.mat("CLAY", (.4, .4, .4), .6)
    if a.stats or a.profile: scene_cost(s)
    if a.profile: gpu_slot(); return profile(S, frames[0])
    if a.save:
        settings(S, 128, 1, final=True); fmt(s, "exr"); save_scene(S, a.save); settings(S, a.spp, a.scale, not a.noblur, not a.nodof, a.final)
    if a.crop:
        x0, y0, x1, y1 = map(float, a.crop.split(","))
        if max(x0, y0, x1, y1) > 1: x0, x1, y0, y1 = x0 / W, x1 / W, y0 / H, y1 / H
        r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
    out = a.out if os.path.isabs(a.out) else P(a.out); os.makedirs(out, exist_ok=True); st = Stats(); base = os.path.join(out, "F" + ("_" + a.tag if a.tag else "")); files = []; exrs = []; times = []
    if frames: gpu_slot()
    for f in frames:
        t = time.time(); s.frame_set(f); s.render.motion_blur_shutter = S.cam_at(f).shutter; png = f"{base}_{f:04d}.png"
        if a.grade or a.exr: fmt(s, "exr"); e = f"{base}_{f:04d}.exr"; s.render.filepath = e; bpy.ops.render.render(write_still=True); exrs.append(e)
        else: fmt(s, "png"); s.render.filepath = png; bpy.ops.render.render(write_still=True)
        files.append(png); times.append(time.time() - t)
        if not a.grade: print(f"STILL {exrs[-1] if a.exr else png}  {times[-1]:.1f}s", flush=True)
    if a.grade and exrs:
        rc = subprocess.run([PY, P("post", "grade.py"), "--shot", "FILM", "--frames", ",".join(map(str, frames)), "--in", *exrs, "--out", *files]).returncode
        if rc: S.warn("post/grade.py failed: only EXR written")
        else:
            for p in files: print("STILL graded", p)
            if not a.exr: [os.remove(e) for e in exrs]
    if a.range and len(files) > 1 and os.path.exists(files[0]): sheet_and_mp4(files, base + f"_{frames[0]:03d}-{frames[-1]:03d}", 24 / a.step, frames)
    if a.stats: st.sample()
    if a.stats and times: print(f"STATS first frame {times[0]:.1f}s, next {sum(times[1:])/max(1,len(times)-1):.1f}s per frame (scale {a.scale}, {a.spp} spp) | VRAM of this scene {st.peak:.1f} GB, whole GPU in use {st.gpu_used():.1f} GB, RAM peak {st.ram():.1f} GB, commit peak {st.ram(1):.1f} GB")
    if WARNINGS: print("WARNINGS:\n  " + "\n  ".join(dict.fromkeys(WARNINGS)))
if __name__ == "__main__":
    try: main()
    except SystemExit: raise
    except BaseException: traceback.print_exc(); sys.stdout.flush(); os._exit(1)

"""FREEFALL master scene (seat O1). Run inside Blender:

blender -b --factory-startup -P seats/o1/master.py -- --frames 1-40,385 --res 960x540 --samples 16 --out frames/x

--frames   1-720 | 1-720x2 | 5,9,200-210          --seats a1,a2 | none     --skip o3
--fmt      png (look preview through common tonemap) | jpg (same, smaller) | exr (linear half float, what the finish needs)
--final    per-frame samples, noise limit and bounces from seats/a2/presets.py (overrides --samples)
--grey     fast blockout: glass becomes a cheap shiny surface, few bounces
--minutes  stop cleanly after this many minutes   --blend x.blend save and quit   --time render again even if finished
--noise 0.03   --no-blur   --no-dof   --exposure 1.0 (previews only)   --max 40 frames in one run (the rule), use chain.py for more
Finished frames are skipped. A missing seat is a printed line, a failing seat is removed again and a stand-in fills in.
"""
import sys, os, time, argparse, traceback, importlib.util
from pathlib import Path
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "common"), str(HERE)]
import freefall_common as fc
import camera as o1cam
import standin
import still

COLLS = ["CAM", "CHANDELIER", "HOUSE", "LIGHTS", "AIR"]
MODS = {}
SEATS = [("a1", "build.py", "HOUSE"), ("a2", "build.py", "LIGHTS"), ("o3", "build.py", "CHANDELIER"), ("o2", "build.py", "CHANDELIER")]


def args():
    a = argparse.ArgumentParser()
    a.add_argument("--frames", default="1"); a.add_argument("--res", default="960x540"); a.add_argument("--samples", type=int, default=16); a.add_argument("--out", default="frames/test"); a.add_argument("--fmt", default="png")
    a.add_argument("--seats", default="all"); a.add_argument("--skip", default=""); a.add_argument("--minutes", type=float, default=13.5); a.add_argument("--max", type=int, default=40)
    a.add_argument("--go", default="", help="used by chain.py: build now, render when this file says go"); a.add_argument("--blend", default=""); a.add_argument("--noise", type=float, default=0.0); a.add_argument("--exposure", type=float, default=1.0)
    for x in ("--no-blur", "--no-dof", "--time", "--grey", "--no-still", "--final"): a.add_argument(x, action="store_true")
    return a.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])


def frame_list(text):
    out = []
    for part in text.split(","):
        part, _, st = part.partition("x"); a, _, b = part.partition("-"); out += list(range(int(a), int(b or a) + 1, int(st or 1)))
    return list(dict.fromkeys(out))


# ------------------------------------------------------------------ building
def run_seat(name, file, coll, scene):
    p = ROOT / "seats" / name / file
    if not p.exists(): print(f"[master] {name}: no {file} yet, skipped"); return False
    before = set(bpy.data.objects); names = ("frame_change_pre", "frame_change_post", "render_pre", "depsgraph_update_post"); hs = {n: list(getattr(bpy.app.handlers, n)) for n in names}
    cam, world, old, t = scene.camera, scene.world, list(sys.path), time.time()
    try:
        sys.path.insert(0, str(p.parent)); spec = importlib.util.spec_from_file_location(f"freefall_{name}_build", p); mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod; spec.loader.exec_module(mod); mod.build(scene, coll); MODS[name] = mod
        print(f"[master] {name}: built in {time.time() - t:.1f} s, {len(set(bpy.data.objects) - before)} objects", flush=True); ok = True
    except BaseException as e:
        if isinstance(e, KeyboardInterrupt): raise
        print(f"[master] !!! {name} FAILED, left out"); traceback.print_exc(); sys.stdout.flush()
        for o in set(bpy.data.objects) - before: bpy.data.objects.remove(o, do_unlink=True)
        for n, l in hs.items():
            h = getattr(bpy.app.handlers, n); [h.remove(x) for x in list(h) if x not in l]
        scene.world = world; ok = False
    sys.path[:] = old; scene.camera = cam
    return ok


def assemble(scene, seats="all", skip="", still_on=True):
    c = {}
    for n in COLLS:
        c[n] = bpy.data.collections.get(n) or bpy.data.collections.new(n)
        if n not in scene.collection.children: scene.collection.children.link(c[n])
    o1cam.build(scene, c["CAM"])
    want = [] if seats == "none" else [s for s in SEATS if (seats == "all" or s[0] in seats.split(",")) and s[0] not in skip.split(",")]
    ok = {n: run_seat(n, f, c[k], scene) for n, f, k in want}
    if not ok.get("a1"): standin.house(scene, c["HOUSE"]); print("[master] stand-in: house")
    if not ok.get("o2"):
        try:
            if seats == "none": raise RuntimeError("stand-ins asked")
            standin.real_rows(scene, c["CHANDELIER"]); print("[master] stand-in: O3's rows with whatever motion there is")
        except Exception as e: print("[master] stand-in: chandelier and motion,", repr(e)[:300]); standin.chandelier(scene, c["CHANDELIER"])
    if not ok.get("a2") and ok.get("a1"): standin.lights(scene, c["LIGHTS"]); print("[master] stand-in: lights")
    dress()
    if ok.get("o2") and still_on:
        o2 = MODS["o2"]; rows = [o for o in getattr(o2, "_obs", {}).values()]
        still.install(scene, o2, [c[k] for k in COLLS], rows); print("[master] still pieces are held inside the shutter")
    return ok


def dress():
    """every part still in O3's clay gets A2's material for its class"""
    try:
        sys.path.insert(0, str(ROOT / "seats/a2")); import materials
    except Exception as e: print("[master] no A2 materials:", repr(e)[:200]); return
    seen, n = {}, 0; sc = bpy.data.collections.get("O2_SHARD_PARTS"); broken = {o.data for o in sc.objects} if sc else set()
    for me in bpy.data.meshes:
        for i, m in enumerate(me.materials):
            if m is None or "o3_class" not in m: continue
            k = m["o3_class"]
            if me in broken and k.startswith("crystal"): k = "crystal_break"
            if k not in seen:
                try: seen[k] = materials.get(k)
                except Exception as e: seen[k] = None; print("[master] !!! material", k, repr(e)[:200])
            if seen[k] and seen[k] is not m: me.materials[i] = seen[k]; n += 1
    print("[master] dressed", n, "slots:", {k: (v.name if v else None) for k, v in seen.items()})


def grey(scene):
    """cheap look for blockouts: transmission becomes a clear shiny surface"""
    for m in bpy.data.materials:
        if not m.node_tree: continue
        t = m.node_tree; glass = any(n.type in ("BSDF_GLASS", "BSDF_REFRACTION") or (n.type == "BSDF_PRINCIPLED" and n.inputs["Transmission Weight"].default_value > .4) for n in t.nodes) or any(k in m.name.lower() for k in ("crystal", "lamp_glass"))
        if not glass or "glow" in m.name.lower(): continue
        t.nodes.clear(); N = t.nodes.new; o, mx, g, tr = N("ShaderNodeOutputMaterial"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfGlossy"), N("ShaderNodeBsdfTransparent")
        g.inputs["Roughness"].default_value = .12; g.inputs["Color"].default_value = (1, .97, .9, 1); mx.inputs[0].default_value = .45; tr.inputs[0].default_value = (.93, .95, 1, 1)
        t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(g.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
    c = scene.cycles; c.max_bounces = 3; c.transmission_bounces = 2; c.glossy_bounces = 2; c.diffuse_bounces = 1; c.transparent_max_bounces = 8; c.denoising_prefilter = "FAST"


# ------------------------------------------------------------------ output
def read(path):
    import OpenImageIO as oiio
    f = oiio.ImageInput.open(str(path)); s = f.spec(); px = np.asarray(f.read_image(0, 0, 0, s.nchannels, "float"), np.float32).reshape(s.height, s.width, s.nchannels); f.close()
    i = [next(k for k, n in enumerate(s.channelnames) if n.split(".")[-1].lower() == c) for c in "rgb"]
    return np.ascontiguousarray(px[..., i])


def save(img, path):
    import OpenImageIO as oiio
    h, w = img.shape[:2]; o = oiio.ImageOutput.create(str(path)); s = oiio.ImageSpec(w, h, 3, "uint8")
    if str(path).endswith("jpg"): s.attribute("compression", "jpeg:93")
    px = np.ascontiguousarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8))
    if not (o.open(str(path), s) and o.write_image(px) and o.close()): raise RuntimeError(f"could not write {path}: {o.geterror()}")


def wait_for_go(p):
    """the scene is built, the GPU still belongs to the run before this one"""
    while True:
        try: word = p.read_text().strip()
        except OSError: word = ""
        if word: print("[master] go file says", word, flush=True); return float((word.split() + ["99"])[1]) if word.startswith("go") else 0.0
        try: old = time.time() - p.with_name("alive").stat().st_mtime
        except OSError: old = 99
        if old > 30: print("[master] chain.py is gone, stopping without rendering", flush=True); return 0.0
        time.sleep(.05)


def main():
    a = args(); t0 = time.time(); scene = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    res = tuple(int(x) for x in a.res.split("x")); fc.setup_render(scene, a.samples, res, not a.no_blur)
    ok = assemble(scene, a.seats, a.skip, not a.no_still)
    r = scene.render; r.resolution_x, r.resolution_y, r.resolution_percentage = *res, 100; r.use_compositing = r.use_sequencer = False; scene.cycles.samples = a.samples
    if a.grey: grey(scene)
    if a.noise: scene.cycles.adaptive_threshold = a.noise
    if a.no_dof: scene.camera.data.dof.use_dof = False
    im = r.image_settings
    if hasattr(im, "media_type"): im.media_type = "IMAGE"
    im.file_format = "OPEN_EXR"; im.color_depth = "16"; im.color_mode = "RGB"; im.exr_codec = "DWAA"; ext = "." + a.fmt.replace("look", "png")
    print(f"[master] scene ready in {time.time() - t0:.1f} s: {len(scene.objects)} objects, seats {ok}", flush=True)
    if a.blend: bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.blend).resolve())); print("[master] saved", a.blend); return
    if a.go:
        a.minutes = min(a.minutes, wait_for_go(Path(a.go))); t0 = time.time()
        if a.minutes <= 0: return
    out = Path(a.out) if Path(a.out).is_absolute() else ROOT / a.out; out.mkdir(parents=True, exist_ok=True)
    frames = [f for f in frame_list(a.frames) if a.time or not (out / f"{f:04d}{ext}").exists()]; times = []
    if len(frames) > a.max: print(f"[master] {len(frames)} frames asked, only the first {a.max} in this run (use chain.py)"); frames = frames[:a.max]
    presets, was = None, None
    if a.final:                                                            # A2's samples, noise limit and bounces per part of the film
        sp = importlib.util.spec_from_file_location("a2_presets", ROOT / "seats/a2/presets.py"); presets = importlib.util.module_from_spec(sp); sp.loader.exec_module(presets)
    for f in frames:
        dst = out / f"{f:04d}{ext}"
        if (time.time() - t0) / 60 > a.minutes: print("[master] out of time, stopping cleanly before frame", f); break
        t = time.time(); tmp = out / f"_part_{os.getpid()}_{f:04d}{ext}"; raw = tmp.with_suffix(".exr")
        try:
            if presets:
                now = presets.apply(scene, f)
                if now != was: print(f"[master] --final from frame {f}: samples, noise, min, bounces = {now}", flush=True); was = now
            r.motion_blur_shutter = o1cam.shutter(f); scene.frame_set(f); r.filepath = str(raw); bpy.ops.render.render(write_still=True)
            if ext != ".exr": save(fc.tonemap(read(raw), a.exposure), tmp); raw.unlink()
            os.replace(tmp, dst); times.append(time.time() - t)
            if a.time or len(times) % 20 == 1 or len(frames) < 20: print(f"[master] frame {f}: {times[-1]:.2f} s, moving {still.stats}", flush=True)
        except Exception:
            print(f"[master] !!! frame {f} failed"); traceback.print_exc(); sys.stdout.flush()
    if times: print(f"[master] {len(times)} frames, mean {np.mean(times):.2f} s, median {np.median(times):.2f} s, total {time.time() - t0:.0f} s")
    left = [f for f in frames if not (out / f"{f:04d}{ext}").exists()]; print("[master] missing:", len(left), left[:10])


if __name__ == "__main__":
    main()

"""Shared helpers for FREEFALL. Plain Python except setup_render and save_look_png (inside Blender).
Only the orchestrator edits this file."""
import os, sys, json, math
from pathlib import Path
import numpy as np

FOLDER = Path(__file__).resolve().parents[1]
FPS, FRAMES = 24, 720
G = 9.81
DROP = 12.0                      # metres from the bottom of the hanging chandelier to the stage floor
HUNG_Z = 12.0                    # z of the chandelier's lowest point while it hangs
T_HIT = math.sqrt(2 * DROP / G)  # physical seconds from the snap to the first touch: 1.564
S_SNAP, S_HIT = 4.0, 18.6        # film seconds

# playback speed (1.0 = real time) at film seconds; smoothly joined, then each block is scaled to hit T_HIT exactly
_PRE = [(0.0, .10), (2.0, .10), (3.2, .05), (4.0, .035)]
_FALL = [(4.0, .035), (5.2, .045), (7.0, .075), (9.4, .075), (10.1, .42), (10.8, .075), (14.0, .085), (16.5, .11), (17.6, .06), (18.6, .022)]
_BOOM = [(18.6, .022), (19.4, .045), (20.6, .095), (21.8, .085), (22.5, .010), (24.9, .006), (25.5, .06), (26.0, 1.0), (30.05, 1.0)]  # 07:56: freezes earlier, at the splash crown


def _rate(keys, s):
    """Smooth interpolation of the speed in log space, flat at every key."""
    x = np.array([k[0] for k in keys]); y = np.log(np.array([k[1] for k in keys]))
    i = np.clip(np.searchsorted(x, s, side="right") - 1, 0, len(x) - 2)
    u = np.clip((s - x[i]) / (x[i + 1] - x[i]), 0, 1)
    u = u * u * u * (u * (6 * u - 15) + 10)
    return np.exp(y[i] + (y[i + 1] - y[i]) * u)


def _build():
    s = np.linspace(0, 30.05, 60101)                     # 0.5 ms steps
    fall = _rate(_FALL, s); m = (s >= S_SNAP) & (s <= S_HIT)
    k = T_HIT / np.trapezoid(fall[m], s[m])
    r = np.where(s < S_SNAP, _rate(_PRE, s) * k, np.where(s <= S_HIT, fall * k, 0.0))
    b = _rate(_BOOM, s)
    w = np.clip((s - S_HIT) / 0.8, 0, 1); w = w * w * (3 - 2 * w)
    r = np.where(s > S_HIT, b * (k * (1 - w) + w), r)
    t = np.concatenate([[0], np.cumsum((r[1:] + r[:-1]) / 2 * np.diff(s))])
    return s, r, t - np.interp(S_SNAP, s, t)


_S, _R, _T = _build()


def F(seconds):
    return round(seconds * FPS) + 1


def S(frame):
    """Film seconds. Frame may be fractional (motion blur)."""
    return (np.asarray(frame, float) - 1) / FPS


def phys(frame):
    """Physical seconds. 0 = the last strand snaps, T_HIT = the finial touches the floor."""
    return np.interp(S(frame), _S, _T)


def rate(frame):
    """Playback speed, 1.0 = real time. Use it for sound and for motion blur sanity."""
    return np.interp(S(frame), _S, _R)


def drop(t):
    """How far a free body has fallen t physical seconds after the snap."""
    t = np.maximum(np.asarray(t, float), 0)
    return 0.5 * G * t * t


def fall_z(frame):
    """z of the chandelier's lowest point as a free body, floor at 0. The real motion after the hit is O2's."""
    return np.maximum(HUNG_Z - drop(phys(frame)), 0.0)


def lin(hex_):
    c = [int(hex_.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def low_priority():
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def setup_render(scene, samples=48, res=(960, 540), motion_blur=True):
    """Cycles on the GPU (OptiX rays, OpenImageDenoise). Prints the device; stop if it isn't the RTX 5090.
    A2 owns the final numbers and hands changes to the orchestrator."""
    import bpy
    low_priority()
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.refresh_devices() if hasattr(prefs, "refresh_devices") else prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    r, c = scene.render, scene.cycles
    r.engine = "CYCLES"
    c.device = "GPU"
    c.samples, c.seed = samples, 7
    c.use_adaptive_sampling = True
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    c.denoising_prefilter = "ACCURATE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    if hasattr(c, "denoising_use_gpu"):
        c.denoising_use_gpu = True
    c.max_bounces, c.transmission_bounces, c.glossy_bounces, c.diffuse_bounces = 12, 12, 6, 2
    c.transparent_max_bounces, c.volume_bounces = 16, 0
    c.sample_clamp_indirect = 6.0
    c.caustics_reflective = c.caustics_refractive = False
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = res[0], res[1], 100
    r.fps = FPS
    r.use_motion_blur, r.motion_blur_shutter = motion_blur, 0.5
    scene.frame_start, scene.frame_end = 1, FRAMES
    scene.view_settings.view_transform = "Standard"
    r.image_settings.file_format = "OPEN_EXR"
    r.image_settings.color_depth = "16"
    print("RENDER DEVICE:", c.device, [d.name for d in prefs.devices if d.use])


def tonemap(rgb, exposure=1.0):
    """The one picture look. Scene-linear float (H, W, 3) to display 0..1. Per channel, so hot gold goes to cream, never pink."""
    x = np.maximum(np.asarray(rgb, dtype=np.float32) * exposure, 0.0)
    x = 0.18 * (x / 0.18) ** 1.12
    y = 1.0 - np.exp(-1.25 * x)
    return np.where(y <= 0.0031308, 12.92 * y, 1.055 * np.power(np.maximum(y, 1e-8), 1 / 2.4) - 0.055)


def save_look_png(exr_path, png_path, exposure=1.0):
    """Inside Blender: load a rendered EXR and write the PNG everybody judges."""
    import bpy
    img = bpy.data.images.load(str(exr_path), check_existing=False)
    img.colorspace_settings.name = "Linear Rec.709"
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    a[..., :3] = tonemap(a[..., :3], exposure)
    a[..., 3] = 1.0
    out = bpy.data.images.new("look", w, h)
    out.colorspace_settings.name = "Non-Color"
    out.pixels.foreach_set(a.ravel())
    out.filepath_raw, out.file_format = str(png_path), "PNG"
    out.save()
    bpy.data.images.remove(img); bpy.data.images.remove(out)


if __name__ == "__main__":
    print("T_HIT", round(T_HIT, 4))
    for s in [0, 1, 2, 3, 3.5, 4, 5, 6, 7, 8, 9, 9.5, 10, 10.5, 11, 12, 13, 14, 15, 16, 17, 17.6, 18, 18.6, 19, 19.4, 20, 21, 22, 22.6, 23.5, 25, 25.5, 26, 27, 28, 30]:
        f = s * FPS + 1
        print(f"{s:5.1f}s f{int(round(f)):4d} speed {float(rate(f)):.4f} t {float(phys(f)):+.4f} after hit {float(phys(f)) - T_HIT:+.4f} bottom z {float(fall_z(f)):6.3f}")

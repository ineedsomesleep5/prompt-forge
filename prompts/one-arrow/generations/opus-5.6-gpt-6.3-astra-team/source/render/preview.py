"""ONE ARROW moving preview of the whole film (ASM).   venv/Scripts/python.exe render/preview.py [--range 1-846] [--step 2] [--scale .333] [--spp 12] [--jobs 2] [--tag 2100] [--nograde] [--without X] [--resume]
Renders the sections of core/sections.json through the queue (every run its own q.py job, so the others keep working), then joins them:  stills/ASM/preview_<tag>.mp4 + _sheet.png
Same command with --resume and the same --tag continues after a stop: finished frames stay. Frames: render/preview/<tag>/"""
import sys, os, json, time, subprocess, argparse, glob, re, shutil
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); PY = os.path.join(ROOT, "venv", "Scripts", "python.exe")
a = argparse.ArgumentParser(); a.add_argument("--range", default="1-846"); a.add_argument("--step", type=int, default=2); a.add_argument("--scale", default=".333"); a.add_argument("--spp", default="12"); a.add_argument("--jobs", type=int, default=2); a.add_argument("--tag", default=time.strftime("%H%M")); a.add_argument("--nograde", action="store_true"); a.add_argument("--without", default=""); a.add_argument("--resume", action="store_true"); a.add_argument("--last", default="", help="sections to render last, R03,R04"); a = a.parse_args()
lo, hi = map(int, a.range.split("-")); out = f"render/preview/{a.tag}"; os.makedirs(out, exist_ok=True); want = list(range(1, 847, a.step)); want = [f for f in want if lo <= f <= hi]
name = lambda f: f"{out}/F_{f:04d}.{ext}"; ext = "png" if a.nograde else "exr"
if not a.resume: [os.remove(p) for p in glob.glob(out + "/F_*.*")]
def mids(s):        # overlap frames that BOTH neighbours render: a real seam test for free
    K = list(SEC); i = K.index(s); return [f for x, y in ((i - 1, i), (i, i + 1)) if x >= 0 and y < len(K) for f in [(SEC[K[y]][0] + SEC[K[x]][1]) // 2] if lo <= SEC[K[x]][1] and SEC[K[y]][0] <= hi and lo <= f <= hi]
def section(s, r):
    prev = [v[1] for v in SEC.values() if v[0] < r[0]]; fr = [f for f in want if r[0] <= f <= r[1] and f > max(prev or [0]) and not os.path.exists(name(f))]
    if not fr: return
    ms = [f for f in mids(s) if not os.path.exists(f"{out}/seam/{s}_{f:04d}.{ext}")]; do = sorted({*fr, *ms}); own = f"{out}/{s}"; os.makedirs(own, exist_ok=True); os.makedirs(f"{out}/seam", exist_ok=True)
    t = time.time(); cmd = [PY, "tools/q.py", "gpu", "--prio", "--timeout", "2400", "--", "--python", "core/film.py", "--", "--sec", f"{r[0]}-{r[1]}", "--frames", ",".join(map(str, do)), "--scale", a.scale, "--spp", a.spp, "--out", own, "--stats"] + ([] if a.nograde else ["--exr"]) + (["--without", a.without] if a.without else [])
    with open(f"{out}/{s}.log", "w") as L: p = subprocess.Popen(cmd, stdout=L, stderr=subprocess.STDOUT)
    def collect(last=False):
        for q in glob.glob(f"{own}/F_*.{ext}"):
            f = int(re.search(r"F_(\d+)", os.path.basename(q))[1])
            if not last and time.time() - os.path.getmtime(q) < 4: continue
            if f in ms: shutil.copyfile(q, f"{out}/seam/{s}_{f:04d}.{ext}")
            os.replace(q, name(f)) if f in fr else os.remove(q)
    while p.poll() is None: time.sleep(3); collect()
    collect(True); rc = p.returncode
    tx = open(f"{out}/{s}.log", errors="replace").read().splitlines(); bad = [x for x in tx if x.startswith("!! WARN") and any(k in x for k in ("FAILED", "missing", "no build"))]
    print(f"{time.strftime('%X')} {s} {len(do)} frames, exit {rc}, {time.time()-t:.0f}s  " + " | ".join(x for x in tx if x.startswith(("STATS", "BUILD "))) + "".join("\n     " + x for x in tx if x.startswith("!! WARN")) + ("\n#### " + s + " IS INCOMPLETE: " + " | ".join(dict.fromkeys(bad)) if bad else ""), flush=True)
def seams():
    import numpy as np, cv2, OpenEXR
    def rd(p):
        with OpenEXR.File(p, separate_channels=True) as e: c = {k: v.pixels for q in e.parts for k, v in q.channels.items()}
        k = [n for n in c if n[-2:] in (".R", ".G", ".B") and "Combined" in n] or ["R", "G", "B"]; i = np.stack([c[n] for n in sorted(k, key=lambda n: "RGB".index(n[-1]))[:3]], -1).astype(np.float32); return 255 * np.clip(i / (i + .25) * 1.2, 0, 1)
    K = list(SEC)
    for x, y in zip(K, K[1:]):
        f = (SEC[y][0] + SEC[x][1]) // 2; P = [f"{out}/seam/{s}_{f:04d}.exr" for s in (x, y)]
        if not all(map(os.path.exists, P)): continue
        A, B = map(rd, P); h, w = A.shape[:2]; z = lambda i: cv2.resize(i, (w // 16, h // 16), interpolation=cv2.INTER_AREA); d = np.abs(z(A) - z(B)).max(-1); j = np.unravel_index(d.argmax(), d.shape); print(f"SEAM {x}|{y} f{f}: mean {d.mean():.2f}, worst block {d.max():.1f} of 255 at x {j[1]/d.shape[1]:.2f} y {j[0]/d.shape[0]:.2f}", "ok" if d.mean() < 1.2 and d.max() < 14 else "<-- LOOK", flush=True)
        cv2.imwrite(f"{out}/seam/{x}_{y}_{f:04d}.png", np.hstack([A, B, np.clip(np.abs(cv2.blur(A, (9, 9)) - cv2.blur(B, (9, 9))) * 6, 0, 255)])[..., ::-1])
SEC = json.load(open("core/sections.json"))
with ThreadPoolExecutor(a.jobs) as ex: list(ex.map(lambda kv: section(*kv), sorted(SEC.items(), key=lambda kv: kv[0] in a.last.split(","))))
if not a.nograde: seams()
have = [f for f in want if os.path.exists(name(f))]; miss = [f for f in want if f not in have]; print("frames", len(have), "missing", miss)
if have and not a.nograde:            # graded in one go like the final film: the steady pass sees the neighbours
    rc = subprocess.run([PY, "post/grade.py", "--in-dir", out, "--out-dir", out, "--jobs", "6"]).returncode; ext = "png"; have = [f for f in have if os.path.exists(name(f))]; print("grade exit", rc, "graded", len(have))
if have:
    lst = f"{out}/list.txt"; open(lst, "w").write("".join(f"file '{os.path.abspath(name(f))}'\nduration {a.step/24:.5f}\n".replace("\\", "/") for f in have)); mp4 = f"stills/ASM/preview_{a.tag}.mp4"; os.makedirs("stills/ASM", exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "fps=24,scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", mp4])
    pick = have[:: max(1, len(have) // 30)]; subprocess.run([PY, "work/ASM/montage.py", mp4[:-4] + "_sheet.png", "6"] + [name(f) for f in pick], env={**os.environ, "TW": "320"}); print("PREVIEW", mp4)

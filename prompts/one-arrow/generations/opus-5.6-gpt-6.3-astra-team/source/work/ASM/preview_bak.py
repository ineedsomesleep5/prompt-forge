"""ONE ARROW moving preview of the whole film (ASM).   venv/Scripts/python.exe render/preview.py [--range 1-846] [--step 2] [--scale .333] [--spp 12] [--jobs 2] [--tag 2100] [--nograde] [--without X] [--resume]
Renders the sections of core/sections.json through the queue (every run its own q.py job, so the others keep working), then joins them:  stills/ASM/preview_<tag>.mp4 + _sheet.png
Same command with --resume and the same --tag continues after a stop: finished frames stay. Frames: render/preview/<tag>/"""
import sys, os, json, time, subprocess, argparse, glob
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); PY = os.path.join(ROOT, "venv", "Scripts", "python.exe")
a = argparse.ArgumentParser(); a.add_argument("--range", default="1-846"); a.add_argument("--step", type=int, default=2); a.add_argument("--scale", default=".333"); a.add_argument("--spp", default="12"); a.add_argument("--jobs", type=int, default=2); a.add_argument("--tag", default=time.strftime("%H%M")); a.add_argument("--nograde", action="store_true"); a.add_argument("--without", default=""); a.add_argument("--resume", action="store_true"); a.add_argument("--last", default="", help="sections to render last, R03,R04"); a = a.parse_args()
lo, hi = map(int, a.range.split("-")); out = f"render/preview/{a.tag}"; os.makedirs(out, exist_ok=True); want = list(range(1, 847, a.step)); want = [f for f in want if lo <= f <= hi]
name = lambda f: f"{out}/F_{f:04d}.{ext}"; ext = "png" if a.nograde else "exr"
if not a.resume: [os.remove(p) for p in glob.glob(out + "/F_*.*")]
def section(s, r):
    prev = [v[1] for v in SEC.values() if v[0] < r[0]]; fr = [f for f in want if r[0] <= f <= r[1] and f > max(prev or [0]) and not os.path.exists(name(f))]
    if not fr: return
    t = time.time(); cmd = [PY, "tools/q.py", "gpu", "--prio", "--timeout", "1500", "--", "--python", "core/film.py", "--", "--sec", f"{r[0]}-{r[1]}", "--frames", ",".join(map(str, fr)), "--scale", a.scale, "--spp", a.spp, "--out", out, "--stats"] + ([] if a.nograde else ["--exr"]) + (["--without", a.without] if a.without else [])
    with open(f"{out}/{s}.log", "w") as L: rc = subprocess.run(cmd, stdout=L, stderr=subprocess.STDOUT).returncode
    tx = open(f"{out}/{s}.log", errors="replace").read().splitlines(); print(f"{time.strftime('%X')} {s} {len(fr)} frames, exit {rc}, {time.time()-t:.0f}s  " + " | ".join(x for x in tx if x.startswith(("STATS", "BUILD "))) + "".join("\n     " + x for x in tx if x.startswith("!! WARN")), flush=True)
SEC = json.load(open("core/sections.json"))
with ThreadPoolExecutor(a.jobs) as ex: list(ex.map(lambda kv: section(*kv), sorted(SEC.items(), key=lambda kv: kv[0] in a.last.split(","))))
have = [f for f in want if os.path.exists(name(f))]; miss = [f for f in want if f not in have]; print("frames", len(have), "missing", miss)
if have and not a.nograde:            # graded in one go like the final film: the steady pass sees the neighbours
    rc = subprocess.run([PY, "post/grade.py", "--in-dir", out, "--out-dir", out, "--jobs", "6"]).returncode; ext = "png"; have = [f for f in have if os.path.exists(name(f))]; print("grade exit", rc, "graded", len(have))
if have:
    lst = f"{out}/list.txt"; open(lst, "w").write("".join(f"file '{os.path.abspath(name(f))}'\nduration {a.step/24:.5f}\n".replace("\\", "/") for f in have)); mp4 = f"stills/ASM/preview_{a.tag}.mp4"; os.makedirs("stills/ASM", exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "fps=24,scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", mp4])
    pick = have[:: max(1, len(have) // 30)]; subprocess.run([PY, "work/ASM/montage.py", mp4[:-4] + "_sheet.png", "6"] + [name(f) for f in pick], env={**os.environ, "TW": "320"}); print("PREVIEW", mp4)

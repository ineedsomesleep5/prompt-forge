"""Several short Blender runs in ONE queue turn; each run builds its scene (CPU) while the run before it still renders, so short runs cost almost no extra time.
python seats/o1/chain.py [--chunk 40] [--budget minutes] -- <the usual master.py arguments>
Only one run renders at a time. Frames that already exist are left out before the runs are cut. Exit code: 0 all runs fine, else the first bad one."""
import sys, os, time, subprocess, threading, tempfile, shutil, re
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
BLENDER = r"C:/Users/rdp/AppData/Local/Programs/Blender/blender-5.2.1-windows-x64/blender.exe"



def frame_list(text):
    out = []
    for part in text.split(","):
        part, _, st = part.partition("x"); a, _, b = part.partition("-"); out += list(range(int(a), int(b or a) + 1, int(st or 1)))
    return list(dict.fromkeys(out))


def run(jobs, budget=9.5):
    """jobs: lists of master arguments"""
    t0 = time.time(); box = Path(tempfile.mkdtemp(prefix="o1_chain_", dir=HERE)); (box / "alive").touch(); end = threading.Event(); codes = []
    def beat():
        while not end.wait(2): os.utime(box / "alive")
    threading.Thread(target=beat, daemon=True).start()
    def start(i):
        p = subprocess.Popen([BLENDER, "-b", "--factory-startup", "-t", "8", "--python-exit-code", "17", "-P", str(HERE / "master.py"), "--", *jobs[i], "--go", str(box / f"go{i}")], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf8", errors="replace")
        ready = threading.Event()
        def pump():
            for line in p.stdout:
                print(line.rstrip(), flush=True)
                if "[master] scene ready" in line: ready.set()
            ready.set()
        th = threading.Thread(target=pump, daemon=True); th.start(); return p, ready, th
    def say(i, word): t = box / f"t{i}"; t.write_text(word); os.replace(t, box / f"go{i}")
    try:
        cur = start(0); i = 0
        while cur:
            cur[1].wait(); left = budget - (time.time() - t0) / 60; word = f"go {left:.3f}" if left > .05 else "stop"; print(f"[chain] run {i + 1} of {len(jobs)}: {word}, {time.time() - t0:.1f} s", flush=True); say(i, word)
            if word == "stop": print("[master] out of time, stopping cleanly before run", i + 1, flush=True)
            nxt = start(i + 1) if word != "stop" and i + 1 < len(jobs) else None
            while cur[0].poll() is None:
                if (time.time() - t0) / 60 > budget + .5: print("[chain] over budget, ending my own run", i + 1, flush=True); cur[0].kill()
                time.sleep(.05)
            cur[2].join(5); codes.append(cur[0].returncode); print(f"[chain] run {i + 1} ended with {codes[-1]}, {time.time() - t0:.1f} s", flush=True)
            cur = nxt; i += 1
    finally:
        end.set(); shutil.rmtree(box, ignore_errors=True)
    return next((c for c in codes if c), 0)


if __name__ == "__main__":
    k = sys.argv.index("--"); own, rest = sys.argv[1:k], sys.argv[k + 1:]; get = lambda a, n, d: a[a.index(n) + 1] if n in a else d
    chunk, budget = int(get(own, "--chunk", 40)), float(get(own, "--budget", get(rest, "--minutes", 9.5)))
    out = Path(get(rest, "--out", "frames/test")); out = out if out.is_absolute() else ROOT / out; ext = "." + get(rest, "--fmt", "png")
    fr = [f for f in frame_list(get(rest, "--frames", "1")) if "--time" in rest or not ((out / f"{f:04d}{ext}").exists() and (out / f"{f:04d}{ext}").stat().st_size > 500)]
    if not fr: print("[chain] nothing to do"); raise SystemExit(0)
    jobs = []
    for a in range(0, len(fr), chunk):
        j = list(rest)
        if "--frames" in j: j[j.index("--frames") + 1] = ",".join(map(str, fr[a:a + chunk]))
        else: j += ["--frames", ",".join(map(str, fr[a:a + chunk]))]
        if "--minutes" in j: j[j.index("--minutes") + 1] = str(budget)
        else: j += ["--minutes", str(budget)]
        jobs.append(j)
    print(f"[chain] {len(fr)} frames in {len(jobs)} runs", flush=True); raise SystemExit(run(jobs, budget))

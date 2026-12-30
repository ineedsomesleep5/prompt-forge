"""The only way this team starts Blender or ffmpeg on this PC.
  python tools/bl.py build  <seat> [file.blend] script.py [-- args]     no rendering. At most 4 at once, 4 threads each
  python tools/bl.py render <seat> <file.blend> frames=.. out=.. [..]   farm/drive.py through the GPU queue
  python tools/bl.py script <seat> [file.blend] script.py [-- args]     your own script that renders, through the GPU queue
  python tools/bl.py ff     <seat> <ffmpeg args...>                     video encode, through the queue, -threads 6
Waits for a free slot and for 7 GB of free RAM. Everything runs on a few cores only (CPU cap)."""
import sys, os, time, subprocess, psutil, msvcrt
ROOT = r"{{FOLDER}}"; TURN = r"{{GPU_TURNS}}"
BL = r"{{BLENDER}}"
FF = r"{{FFMPEG}}"
me = psutil.Process(); me.cpu_affinity(list(range(6, 16))); me.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
mode, seat, a = sys.argv[1], sys.argv[2], sys.argv[3:]
def ram():
    n = 0
    while psutil.virtual_memory().available < 7e9:
        if n % 12 == 0: print("waiting for free RAM", flush=True)
        n += 1; time.sleep(5)
def blargs(a):
    cmd = [BL, "-b", "--factory-startup", "-noaudio", "-t", "4" if mode == "build" else "8"]
    if a and a[0].lower().endswith(".blend"): cmd.append(os.path.abspath(a.pop(0)))
    return cmd + ["--python-exit-code", "1", "--python", os.path.abspath(a[0])] + a[1:]
if mode == "build":
    d = os.path.join(ROOT, "tools", "slots"); os.makedirs(d, exist_ok=True); lock = None; t = time.time()
    while lock is None:
        for i in range(4):
            f = open(os.path.join(d, f"{i}.lock"), "a+")
            try: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); lock = f; break
            except OSError: f.close()
        else: time.sleep(1.5)
    if time.time() - t > 3: print(f"waited {time.time()-t:.0f}s for a build slot", flush=True)
    ram(); sys.exit(subprocess.call(blargs(a)))
if mode == "render": blend = os.path.abspath(a[0]); cmd = [BL, "-b", "--factory-startup", "-noaudio", blend, "--python-exit-code", "1", "--python", os.path.join(ROOT, "farm", "drive.py"), "--"] + a[1:]
elif mode == "script": cmd = blargs(a)
elif mode == "ff": cmd = [FF, "-hide_banner", "-y", "-threads", "6"] + a
else: sys.exit(__doc__)
ram(); sys.exit(subprocess.call(["node", TURN, "--name", f"closing-{seat}", "--"] + cmd))

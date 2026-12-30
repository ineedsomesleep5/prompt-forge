"""clip.py R11 [R10 ..]   finished farm frames of whole sections -> graded clip stills/ASM/final_<sec>.mp4 (1080p, no sound) + pops check. Frames in tmp/clip/<sec>."""
import sys, os, glob, subprocess, re
PY = os.path.abspath("venv/Scripts/python.exe")
for s in sys.argv[1:]:
    d = f"tmp/clip/{s}"; os.makedirs(d, exist_ok=True); P = sorted(glob.glob(f"render/frames/{s}/[0-9][0-9][0-9][0-9].exr"))
    for p in P:
        q = f"{d}/F_{os.path.basename(p)}"
        if not os.path.exists(q): os.link(p, q)
    r = subprocess.run([PY, "post/grade.py", "--in-dir", d, "--out-dir", d, "--jobs", "4"], capture_output=True, text=True); print(s, len(P), "frames", (r.stdout.strip().splitlines() or [r.stderr[-300:]])[-1])
    f0 = int(os.path.basename(P[0])[:4]); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-start_number", str(f0), "-i", f"{d}/F_%04d.png", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", f"stills/ASM/final_{s}.mp4"])
    r = subprocess.run([PY, "render/pops.py", d], capture_output=True, text=True); print("\n".join((r.stdout + r.stderr[-300:]).strip().splitlines()[-6:])); print("CLIP", f"stills/ASM/final_{s}.mp4")

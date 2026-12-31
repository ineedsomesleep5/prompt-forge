"""python seats/o1/movie.py <dir> <out.mp4> [step=2] [ext=jpg]  blockout movie (24/step fps)"""
import sys, subprocess
from pathlib import Path
d, o = Path(sys.argv[1]), sys.argv[2]; st = int(sys.argv[3]) if len(sys.argv) > 3 else 2; ex = sys.argv[4] if len(sys.argv) > 4 else "jpg"
fs = [d / f"{f:04d}.{ex}" for f in range(1, 721, st)]; have = [f for f in fs if f.exists()]; last = have[0]; l = d / "list.txt"; t = []
for f in fs:
    if f.exists(): last = f
    t.append(f"file '{last.name}'\nduration {st / 24:.6f}")
l.write_text("\n".join(t)); r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(l), "-r", "24", "-pix_fmt", "yuv420p", "-crf", "20", o]); print(o, len(have), "of", len(fs), "frames, code", r.returncode)

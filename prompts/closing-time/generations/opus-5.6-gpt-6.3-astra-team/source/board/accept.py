"""Director's own acceptance of final/closing-time.mp4. python board/accept.py [movie]
Atoms, stream facts, full decode, frames every 2 s and round every join as PNG, compared with frames/final."""
import sys, os, re, struct, subprocess, json, hashlib
import numpy as np, cv2
ROOT = r"{{FOLDER}}"; PY = r"{{PYTHON}}"
mov = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "final", "closing-time.mp4"))
out = os.path.join(ROOT, "board", "accept"); os.makedirs(out, exist_ok=True)
size = os.path.getsize(mov); atoms = []
with open(mov, "rb") as f:
    p = 0
    while p < size:
        f.seek(p); n, t = struct.unpack(">I4s", f.read(8))
        if n == 1: n = struct.unpack(">Q", f.read(8))[0]
        if n == 0: n = size - p
        atoms.append(t.decode("latin1")); p += n
print("sha256", hashlib.sha256(open(mov, "rb").read()).hexdigest()); print("atoms", atoms, "faststart", atoms.index("moov") < atoms.index("mdat"), "bytes", size, "Mbit/s total", round(size * 8 / 60 / 1e6, 2))
want = sorted(set([1] + list(range(48, 1441, 48)) + [f + d for f in (97, 277, 421, 577, 745, 868, 1105) for d in (-2, -1, 0, 1)] + [1437, 1438, 1439, 1440]))
sel = "+".join(f"eq(n\\,{f-1})" for f in want)
r = subprocess.run([PY, os.path.join(ROOT, "tools", "bl.py"), "ff", "DIRECTOR", "-i", mov, "-filter_complex", f"[0:v]split=2[a][b];[b]select='{sel}'[c]",
                    "-map", "[a]", "-f", "null", "-", "-map", "0:a", "-c:a", "pcm_s24le", os.path.join(out, "sound.wav"),
                    "-map", "[c]", "-fps_mode", "passthrough", os.path.join(out, "x%03d.png")], capture_output=True, text=True, encoding="utf8", errors="replace")
for l in r.stderr.splitlines():
    if re.search(r"Stream #0:\d.*(Video|Audio)|Duration|rror|nvalid|corrupt|^frame=.*Lsize", l): print(l.strip()[-330:])
print("exit", r.returncode); rows = []
for i, f in enumerate(want, 1):
    src = os.path.join(out, f"x{i:03d}.png"); dst = os.path.join(out, f"f{f:04d}.png")
    if not os.path.exists(src): print("MISSING", f); continue
    if os.path.exists(dst): os.remove(dst)
    os.rename(src, dst); a = cv2.imread(dst).astype(float); b = cv2.imread(os.path.join(ROOT, "frames", "final", f"f{f:04d}.png")).astype(float)
    rows.append((f, round(np.abs(a - b).mean(), 2), round(float(20 * np.log10(255 / max(1e-6, np.sqrt(((a - b) ** 2).mean())))), 1), round((a - b).mean(), 2)))
print("frame, mean abs difference to the finished picture, PSNR, level shift"); print(rows)
print("worst PSNR", min(rows, key=lambda x: x[2]), "largest level shift", max(rows, key=lambda x: abs(x[3])))

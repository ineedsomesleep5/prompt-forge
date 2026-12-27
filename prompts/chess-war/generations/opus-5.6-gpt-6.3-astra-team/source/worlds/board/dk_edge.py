"""dk_edge.py dir prefix frames... : own full-size frames against the kept final frames, then the steps from frame to frame in both"""
import sys, os, numpy as np
from PIL import Image
D, P, fr = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]; F = "{{FOLDER}}/final/frames/f_%04d.png"
def ld(p): return np.asarray(Image.open(p).convert("RGB")).astype(np.int16) if os.path.exists(p) else None
a = {f: ld(os.path.join(D, P % f)) for f in fr}; b = {f: ld(F % f) for f in fr}
for f in fr:
    if a[f] is None or b[f] is None: print(f, "missing", a[f] is None, b[f] is None); continue
    d = np.abs(a[f]-b[f]); t = d[:700]; print(f, "against film: mean %.3f, upper part %.3f, 99.9%% %.0f, brightness %+.3f" % (d.mean(), t.mean(), np.percentile(d, 99.9), (a[f]-b[f]).mean()))
for f in fr:
    if f+1 in fr and a[f] is not None and a[f+1] is not None: print("%d>%d step new %.2f film %.2f | film %d then new %d %.2f | new then film %.2f" % (f, f+1, np.abs(a[f+1]-a[f]).mean(), np.abs(b[f+1]-b[f]).mean(), f, f+1, np.abs(a[f+1]-b[f]).mean(), np.abs(b[f+1]-a[f]).mean()))

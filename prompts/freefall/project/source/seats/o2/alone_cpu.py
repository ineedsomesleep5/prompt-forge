"""single frame against run on the current set, tables only, no render: blender -b --factory-startup -P alone_cpu.py"""
import sys, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; src = (H / "alone.py").read_text().split("def shot(")[0]; __file__ = str(H / "alone.py"); exec(compile(src, "a", "exec"))
for f in (206, 241, 262, 360, 480, 630, 685):
    s.frame_set(f); A = grab(); s.frame_set(3); [s.frame_set(k, subframe=u) for k in (f - 2, f - 1) for u in (0., .25, .75)]; s.frame_set(f); B = grab(); print("SAME", f, all(np.array_equal(x, y) for x, y in zip(A, B)), len(A[2]), flush=True)

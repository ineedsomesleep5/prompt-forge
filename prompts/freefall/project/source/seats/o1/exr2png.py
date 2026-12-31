"""blender -b --factory-startup -P seats/o1/exr2png.py -- <dir with exr> [more dirs]   writes png next to them; with exactly two dirs also prints the difference"""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "common")]
D = [Path(x) for x in sys.argv[sys.argv.index("--") + 1:]]; sys.argv = sys.argv[:1] + ["--"]
import master, numpy as np, freefall_common as fc
for d in D:
    for p in sorted(d.glob("[0-9]*.exr")): master.save(fc.tonemap(master.read(p)), p.with_suffix(".png"))
if len(D) == 2:
    for p in sorted(D[0].glob("[0-9]*.exr")):
        a, b = (fc.tonemap(master.read(x / p.name)) for x in D); e = np.abs(a - b); print("[diff]", p.stem, "mean", e.mean().round(4), "p99", np.quantile(e, .99).round(3))

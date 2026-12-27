"""full-size look at a frame: 6 crops 720x600 side by side in two halves -> director/work/verify/e_<f>_top.jpg / _low.jpg. python director/edge.py 151 160 ..."""
import sys, subprocess, os
R = r"{{FOLDER}}"
for a in sys.argv[1:]:
    f = a if os.path.sep in a or "/" in a else R+r"\final\frames\f_%04d.png" % int(a); n = os.path.splitext(os.path.basename(f))[0].replace("f_", "").replace("p_", "p")
    for nm, y in (("top", 0), ("low", 900)): subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, "-vf", "crop=1440:900:0:%d" % y, "-q:v", "2", R+r"\director\work\verify\e_%s_%s.jpg" % (n, nm)])
print("ok")

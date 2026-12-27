"""king version 2 against the kept final frames (must be equal from 1543 on) and the step 1541>1542>1543 on version 2"""
import subprocess, numpy as np, os
R = r"{{FOLDER}}"; V = R+r"\director\work\verify\king2\f_%04d.png"; F = R+r"\final\frames\f_%04d.png"
def rd(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout, np.uint8).astype(np.int16).reshape(1800, 1440, 3)
for f in (1530, 1541, 1542, 1543, 1560, 1600, 1650):
    if os.path.exists(V % f) and os.path.exists(F % f): d = np.abs(rd(V % f)-rd(F % f)); print(f, "new against old: mean %.3f, over 8/255: %.3f %%, max %d" % (d.mean(), 100*(d.max(-1) > 8).mean(), d.max()), "MUST BE EQUAL" if f >= 1543 else "")
s = [rd(V % f) for f in (1541, 1542, 1543)]; g = rd(F % 1544)
print("steps new 1541>1542 %.2f, 1542>1543 %.2f, 1543>1544(kept) %.2f, 1542(new)>1543(kept) %.2f" % (np.abs(s[1]-s[0]).mean(), np.abs(s[2]-s[1]).mean(), np.abs(g-s[2]).mean(), np.abs(rd(F % 1543)-s[1]).mean()))

"""king version 3 (director/work/verify/king3) against the kept final frames; outside 1543-1712 it must be equal (noise under about 0.6 of 255)"""
import subprocess, numpy as np, os, glob
R = r"{{FOLDER}}"; V = R+r"\director\work\verify\king3\f_%04d.png"; F = R+r"\final\frames\f_%04d.png"
def rd(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout, np.uint8).astype(np.int16).reshape(1800, 1440, 3)
for p in sorted(glob.glob(R+r"\director\work\verify\king3\f_*.png")):
    f = int(p[-8:-4]); a, b = rd(p), rd(F % f); d = np.abs(a-b); print(f, "mean %.2f, over 8/255 %.2f %%, brightness %+.2f" % (d.mean(), 100*(d.max(-1) > 8).mean(), a.mean()-b.mean()), "" if 1543 <= f <= 1712 else "MUST BE EQUAL")
def st(x, y): return "%.2f" % np.abs(x-y).mean()
print("1542 kept > 1543 new", st(rd(F % 1542), rd(V % 1543)), "| 1541>1542 film", st(rd(F % 1541), rd(F % 1542)), "| 1543>1544 film", st(rd(F % 1543), rd(F % 1544)))
print("1712 new > 1713 kept", st(rd(V % 1712), rd(F % 1713)), "| 1711>1712 film", st(rd(F % 1711), rd(F % 1712)), "| 1713>1714 film", st(rd(F % 1713), rd(F % 1714)))

"""how much single pixels jump between consecutive frames after removing the camera's global shift: python flick.py f1.png f2.png ... (mean / 99.5 % of the second difference)"""
import sys, subprocess, numpy as np
FF = r"{{FFMPEG}}"
def rd(p): r = subprocess.run([FF, "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "gray", "-vf", "scale=540:675", "-"], capture_output=True).stdout; return np.frombuffer(r, np.uint8).reshape(675, 540).astype(float)
A = [rd(p) for p in sys.argv[1:]]; box = (slice(400, 675), slice(0, 330))
for a, b, c in zip(A, A[1:], A[2:]): d = np.abs(a-2*b+c)[box]; print("2nd difference in the city corner: mean %.1f, 99.5%% %.0f" % (d.mean(), np.percentile(d, 99.5)))

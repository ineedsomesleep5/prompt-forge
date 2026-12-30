"""finalcheck.py render/ONE_ARROW.mp4 : the finished file against render/graded, frame by frame (order, black tail, level, size), streams and length"""
import sys, subprocess, json, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
p = sys.argv[1]; W, H = 320, 180; cv2.setNumThreads(1)
j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p], capture_output=True, text=True).stdout)
for s in j["streams"]: print({k: s.get(k) for k in ("codec_name", "profile", "pix_fmt", "width", "height", "r_frame_rate", "nb_frames", "duration", "color_range", "color_space", "color_transfer", "color_primaries", "sample_rate", "channels", "bit_rate") if s.get(k)})
print("length", j["format"]["duration"], "size MB", round(int(j["format"]["size"]) / 1e6, 1), "tags", j["format"].get("tags"))
b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-map", "0:v:0", "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"], capture_output=True); V = np.frombuffer(b.stdout, np.uint8).reshape(-1, H, W, 3).astype(np.float32); print("frames decoded", len(V), b.stderr.decode()[:200])
def g(f): i = cv2.imread(f"render/graded/{f:04d}.png", cv2.IMREAD_UNCHANGED); return cv2.resize(i[..., :3].astype(np.float32) / 257, (W, H), interpolation=cv2.INTER_AREA)
with ThreadPoolExecutor(8) as ex: G = np.stack(list(ex.map(g, range(1, 847))))
n = min(len(V), 846); d = np.abs(V[:n] - G[:n]).mean((1, 2, 3)); lv = (V[:n] - G[:n]).mean((1, 2, 3)); print("difference to graded: mean %.2f max %.2f at f%d | level %.2f .. %.2f of 255" % (d.mean(), d.max(), d.argmax() + 1, lv.min(), lv.max()), "worst", [(int(k) + 1, round(float(d[k]), 1)) for k in np.argsort(d)[::-1][:6]])
o = [f + 1 for f in range(1, n - 1) if min(np.abs(V[f] - G[f - 1]).mean(), np.abs(V[f] - G[f + 1]).mean()) < d[f]]; print("frames nearer to a neighbour (wrong order):", len(o), o[:10]); print("after f846: brightest value", V[846:].max() if len(V) > 846 else "none", "frames", len(V) - n)

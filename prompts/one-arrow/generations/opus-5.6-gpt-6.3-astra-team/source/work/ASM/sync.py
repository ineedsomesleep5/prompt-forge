import subprocess, numpy as np
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "render/ONE_ARROW_X.mp4", "-map", "0:a:0", "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout, np.float32)
h = 480; e = np.array([np.sqrt((a[i:i + h] ** 2).mean()) for i in range(0, len(a) - h, h)]) + 1e-5; L = 20 * np.log10(e); r = L[3:] - np.array([L[max(0, i - 6):i + 1].mean() for i in range(len(L) - 3)])          # 10 ms steps
o = []
for i in np.argsort(r)[::-1]:
    if all(abs(i - k) > 25 for k in o): o.append(i)
    if len(o) == 14: break
print("sharpest sound onsets (film frame, dB rise):", sorted((round((i + 2) * .01 * 24 + 1, 1), round(float(r[i]), 1)) for i in o)); print("tail after f846: dB", L[int(845 / 24 * 100):][::25].round(0))

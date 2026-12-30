"""sound of each finished file against its WAV: delay in samples in 9 windows, gain, length, tail; own method (cross-correlation), not mux.py"""
import subprocess, numpy as np
from scipy.signal import fftconvolve
def dec(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-map", "0:a:0", "-f", "f32le", "-ac", "2", "-ar", "48000", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2)
W = {k: dec(k) for k in ("sound/one_arrow_mix.wav", "sound/one_arrow_no_score.wav")}
for p, w in (("render/ONE_ARROW_X.mp4", "sound/one_arrow_mix.wav"), ("render/ONE_ARROW.mp4", "sound/one_arrow_mix.wav"), ("render/ONE_ARROW_no_music.mp4", "sound/one_arrow_no_score.wav"), ("render/ONE_ARROW_master.mov", "sound/one_arrow_mix.wav")):
    a, b = dec(p), W[w]; r = []
    for t in range(1, 36, 4):
        i = t * 48000; x = a[i:i + 48000].mean(1); y = b[i - 2400:i + 50400].mean(1)
        if np.abs(y).max() < 1e-4: r.append("quiet"); continue
        c = fftconvolve(y, x[::-1], "valid"); k = int(c.argmax()); z = y[k:k + 48000]; r.append((k - 2400, round(float(np.corrcoef(x, z)[0, 1]), 4)))
    n = min(len(a), len(b)); s = 1 if np.corrcoef(a[:n, 0], b[:n, 0])[0, 1] > np.corrcoef(a[:n, 0], b[:n, 1])[0, 1] else -1
    print(p, "| seconds", len(a) / 48000, "wav", len(b) / 48000, "| L/R right way" if s > 0 else "| L/R SWAPPED", "| level dB", round(20 * np.log10(np.sqrt((a[:n] ** 2).mean() / (b[:n] ** 2).mean())), 2), "peak", round(float(np.abs(a).max()), 3), "\n   (delay in samples, likeness) at 1,5..33 s:", r)

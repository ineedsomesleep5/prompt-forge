"""python board/snd.py file.wav : half-second RMS dB, band split and stereo width, one line per second"""
import sys, wave, numpy as np
w = wave.open(sys.argv[1]); n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth(); sr = w.getframerate(); b = np.frombuffer(w.readframes(n), np.uint8).reshape(-1, sw)
if sw == 3: x = (b[:, 0].astype(np.int32) | b[:, 1].astype(np.int32) << 8 | b[:, 2].astype(np.int32) << 16); x = np.where(x >= 1 << 23, x - (1 << 24), x) / (1 << 23)
else: x = np.frombuffer(b.tobytes(), np.int16) / 32768
x = x.reshape(-1, ch); db = lambda v: 10 * np.log10(np.mean(v ** 2) + 1e-12); print(n / sr, "s", sr, ch, sw * 8, "bit peak", round(20 * np.log10(np.abs(x).max()), 2))
h = sr // 2
for s in range(60):
    a = x[s * sr:(s + 1) * sr]; m = a.mean(1); F = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2; f = np.fft.rfftfreq(len(m), 1 / sr); T = F.sum() + 1e-20
    e = [10 * np.log10(F[(f >= lo) & (f < hi)].sum() / T + 1e-9) for lo, hi in ((20, 120), (120, 500), (500, 2000), (2000, 6000), (6000, 20000))]
    side = db((a[:, 0] - a[:, 1]) / 2) - db(m); r = (db(a[:h]), db(a[h:])); print(f"{s:2d} {r[0]:6.1f} {r[1]:6.1f} | " + " ".join(f"{v:5.0f}" for v in e) + f" | side {side:5.1f} " + "#" * int(max(0, (max(r) + 60) / 1.5)))

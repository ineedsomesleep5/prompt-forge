"""quick look at the sparks from the film camera without Blender: fall_view.py OUT f,f,f"""
import sys, json, struct, numpy as np; from PIL import Image
D = np.load("cache/FIRE/fall/fall.npz"); fh = open("cache/FIRE/fall/fall.pc2", "rb"); h = fh.read(32); nv = struct.unpack("<i", h[16:20])[0]; F0 = int(D["F0"]); C = {int(e["n"]): e for e in json.load(open("core/cams/FILM.json"))["f"]}; out = []
for f in map(int, sys.argv[2].split(",")):
    fh.seek(32 + (f - F0) * nv * 12); A = np.frombuffer(fh.read(nv * 12), np.float32).reshape(-1, 3); e = C[f]; w, x, y, z = e["quat"]
    M = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    c = (A - np.array(e["loc"])) @ M; k = e["lens"] / 36 * 1920; u = 960 + c[:, 0] / -c[:, 2] * k; v = 540 - c[:, 1] / -c[:, 2] * k; n = nv - 14 * 8; q = np.stack((u, v), 1)[:n].reshape(-1, 4, 2); g1, g2 = q[:, 1] - q[:, 0], q[:, 3] - q[:, 0]; ar = np.abs(g1[:, 0] * g2[:, 1] - g1[:, 1] * g2[:, 0]); m = q.mean(1); I = np.zeros((1080, 1920)); ap = e["lens"] / e["fstop"] / 1000 * k * abs(1 / e["focus"] - 1 / 80.); R = max(1., ap / 2)
    yy, xx = np.mgrid[-12:13, -12:13]; disc = np.clip(R + .5 - np.hypot(xx, yy), 0, 1); disc /= disc.sum(); H = D["heat"][:n:4]
    for (a, b), r, t in zip(m, ar, H):
        a, b = int(a), int(b)
        if 12 < a < 1907 and 12 < b < 1067 and r > 0: I[b - 12:b + 13, a - 12:a + 13] += disc * r * (t ** 4) * 9
    r = np.dstack((1 - np.exp(-I * 1.6), 1 - np.exp(-I * .75), 1 - np.exp(-I * .22))) ** .45; cx = int(np.clip(np.median(m[:, 0]), 320, 1600)); cy = int(np.clip(np.median(m[:, 1]), 270, 800)); out.append((r[cy - 270:cy + 270, cx - 320:cx + 320] * 255).astype(np.uint8)); print(f, "blur radius", round(R, 1), "centre", cx, cy)
Image.fromarray(np.hstack(out)).save(sys.argv[1])

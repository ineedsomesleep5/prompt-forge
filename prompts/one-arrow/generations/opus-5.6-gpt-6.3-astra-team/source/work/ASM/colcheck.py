import subprocess, numpy as np, cv2
def dec(p, f, m): 
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str((f - 1) / 24), "-i", p, "-frames:v", "1", "-vf", f"scale=1920:1080:in_color_matrix={m}:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+bicubic,format=bgr24", "-f", "rawvideo", "-"], capture_output=True).stdout; return np.frombuffer(b, np.uint8).reshape(1080, 1920, 3).astype(np.float32)
for f in (424, 480, 329):
    g = cv2.imread(f"render/graded/{f:04d}.png", -1)[..., :3].astype(np.float32) / 257; fire = (g[..., 2] > 200) & (g[..., 0] < 120)
    for m in ("bt709", "bt601"):
        x = dec("render/ONE_ARROW_X.mp4", f, m); print(f, m, "all BGR diff", (x - g).mean((0, 1)).round(2), "in fire", (x - g)[fire].mean(0).round(2), "PSNR", round(float(10 * np.log10(255 ** 2 / ((x - g) ** 2).mean())), 1))
g = [cv2.imread(f"render/graded/{f:04d}.png") for f in (329, 424)]; x = [dec("render/ONE_ARROW_X.mp4", f, "bt709").astype(np.uint8) for f in (329, 424)]
cv2.imwrite("stills/ASM/x_vs_graded.png", np.vstack([np.hstack([a[y:y + 540, u:u + 900], b[y:y + 540, u:u + 900]]) for a, b, y, u in ((g[0], x[0], 300, 200), (g[1], x[1], 420, 60))]))

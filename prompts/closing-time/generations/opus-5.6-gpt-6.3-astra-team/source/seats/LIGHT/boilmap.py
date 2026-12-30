"""boilmap.py dir f out : picture of what boil.py measures (difference to the frame before after taking the camera move out, x8) beside the frame"""
import sys; d, f, o = sys.argv[1], int(sys.argv[2]), sys.argv[3]; sys.argv = ["", d, "1", "0"]
exec(open("{{FOLDER}}/seats/LIGHT/boil.py", encoding="utf8").read())
g, P = load(f), load(f - 1); fl = dis.calc(g.astype(np.uint8), P.astype(np.uint8), None); h, k = g.shape; X, Y = np.meshgrid(np.arange(k, dtype=np.float32), np.arange(h, dtype=np.float32)); D = g - cv2.remap(P, X + fl[..., 0], Y + fl[..., 1], cv2.INTER_LINEAR)
m = np.clip(128 + 8 * cv2.GaussianBlur(D, (0, 0), 3), 0, 255); cv2.imwrite(o, np.hstack([cv2.resize(g, (960, 540)), cv2.resize(m, (960, 540))]).astype(np.uint8))

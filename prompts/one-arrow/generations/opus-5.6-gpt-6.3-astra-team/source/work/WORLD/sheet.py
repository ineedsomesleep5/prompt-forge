import sys, cv2, numpy as np, os
a, out, w, n = sys.argv[1:5]; F = [int(x) for x in a.split(",")]; T = []
for f in F:
    p = f"tmp/LOOK/pv1/F_{f:04d}.png"
    if not os.path.exists(p): p = f"tmp/LOOK/pv1/F_{f+1:04d}.png"
    im = cv2.imread(p); im = np.zeros((360, 640, 3), np.uint8) if im is None else im; im = cv2.resize(im, (int(w), int(w) * 9 // 16), interpolation=cv2.INTER_AREA); cv2.putText(im, str(f), (8, 22), 0, .6, (0, 255, 255), 1, 16); T.append(im)
n = int(n)
while len(T) % n: T.append(T[-1] * 0)
cv2.imwrite(out, np.vstack([np.hstack(T[i:i + n]) for i in range(0, len(T), n)]), [1, 88])

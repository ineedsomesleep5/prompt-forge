"""gr.py out.png cols width file.exr ... : grade any EXR (frame number = last 4 digits) with the live grade, one sheet"""
import sys, re; sys.path.insert(0, "post"); sys.path.insert(0, "work/LOOK"); import numpy as np, cv2, grade; from lg import load
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); T = []
for p in sys.argv[4:]:
    f = int(re.findall(r"(\d{4})\.exr", p)[0]); G, m = load(p); a = grade.grade(np.ascontiguousarray(G[""]), m, f, {}); a = cv2.resize(a, (w, round(w * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA); T.append(cv2.putText(a, f"{f} {p.split('/')[1]}", (8, 20), 0, .5, (255, 255, 255), 1, cv2.LINE_AA))
while len(T) % c: T.append(np.zeros_like(T[0]))
cv2.imwrite(o, np.vstack([np.hstack(T[i:i + c]) for i in range(0, len(T), c)]))

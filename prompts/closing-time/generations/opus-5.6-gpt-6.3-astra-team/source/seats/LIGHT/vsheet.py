"""vsheet.py out.png cols dir : grade every <name>_fNNNN.exr in dir and tile them 1:1"""
import sys, re, glob, os; sys.path.insert(0, r"{{FOLDER}}/common"); import grade, cv2, numpy as np
R = []
for p in sorted(glob.glob(sys.argv[3] + "/*_f*.exr"), key=os.path.getmtime): f = int(re.findall(r"_f(\d{4})", p)[-1]); g = grade.grade(grade.add_air(grade.read(p), f"{sys.argv[3]}/air/f{f:04d}.exr", f), f); g = np.ascontiguousarray(g); cv2.putText(g, os.path.basename(p)[:-4], (8, 24), 0, .7, (255, 255, 0), 2); R.append(g)
c = int(sys.argv[2]); R += [np.zeros_like(R[0])] * (-len(R) % c); S = np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)]); W = int(sys.argv[4]) if len(sys.argv) > 4 else 0
if W: S = cv2.resize(S, (W, int(S.shape[0] * W / S.shape[1])), interpolation=cv2.INTER_AREA)
cv2.imwrite(sys.argv[1], cv2.cvtColor(S, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])

"""sheet_final.py out.jpg f f f ... : contact sheet of finished frames, 3 per row"""
import sys, os, cv2, numpy as np
R = []
for f in map(int, sys.argv[2:]):
    p = f"{{FOLDER}}/frames/final/f{f:04d}.png"; i = cv2.resize(cv2.imread(p), (768, 432), interpolation=cv2.INTER_AREA) if os.path.exists(p) else np.zeros((432, 768, 3), np.uint8); cv2.putText(i, f"f{f}", (8, 26), 0, .8, (255, 255, 255), 2); R.append(i)
R += [np.zeros_like(R[0])] * (-len(R) % 3); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(R[k:k+3]) for k in range(0, len(R), 3)]))

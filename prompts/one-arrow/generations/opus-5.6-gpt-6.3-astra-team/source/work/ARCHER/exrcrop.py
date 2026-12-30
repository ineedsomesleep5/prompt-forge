import sys, os; os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import cv2, numpy as np
i = cv2.imread(sys.argv[1], cv2.IMREAD_UNCHANGED)[..., :3]; x0, x1, y0, y1 = map(int, sys.argv[3:7]); c = i[y0:y1, x0:x1]; print(i.shape, c.min((0, 1)), c.max((0, 1)))
lo, hi = np.percentile(c, 1), np.percentile(c, 99); g = np.clip((c - lo) / (hi - lo), 0, 1) ** .6 * 255; cv2.imwrite(sys.argv[2], cv2.resize(g.astype(np.uint8), None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))

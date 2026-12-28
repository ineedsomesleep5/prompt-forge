"""the film's real view transform (AgX, Medium High Contrast) for numpy pictures: agx(linear rgb) -> 0..1"""
import numpy as np
from scipy.ndimage import map_coordinates
L = np.load(r"D:\Blender Videos\museum\worlds\starry\work\agx.npy"); N = L.shape[0]
def agx(x):
    q = (np.log2(np.maximum(x, 2.**-11))+11)/17*(N-1); q = np.clip(q, 0, N-1).reshape(-1, 3).T; return np.stack([map_coordinates(L[..., i], q, order=1) for i in range(3)], -1).reshape(x.shape).clip(0, 1)
if __name__ == "__main__":                                              # swatches: colour x brightness, to pick lights that keep their colour
    import cv2; C = [(1., .62, .10), (1., .50, .05), (1., .38, .02), (1., .72, .22), (.95, .85, .10), (.55, .80, .30), (.36, .68, 1.), (.10, .40, 1.), (.03, .16, 1.), (.018, .08, .6), (.6, .02, .004), (1., .12, .01)]; E = [.05, .1, .2, .4, .7, 1, 1.5, 2.5, 4, 8, 16]
    a = np.array([[np.array(c)*e for e in E] for c in C]); o = (agx(a)*255).astype(np.uint8)[..., ::-1]; o = cv2.resize(o, (len(E)*90, len(C)*46), interpolation=cv2.INTER_NEAREST).copy()
    for i, c in enumerate(C): cv2.putText(o, str(c), (4, i*46+28), 0, .38, (255, 255, 255), 1, cv2.LINE_AA)
    for j, e in enumerate(E): cv2.putText(o, str(e), (j*90+30, 14), 0, .42, (0, 0, 255), 1, cv2.LINE_AA)
    cv2.imwrite(r"work\swatch.jpg", o)

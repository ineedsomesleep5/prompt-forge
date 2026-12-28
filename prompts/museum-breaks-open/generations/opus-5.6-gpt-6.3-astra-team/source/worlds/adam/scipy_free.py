"""nearest points without scipy (Blender's python has none)"""
import numpy as np
def nearest(A, B, chunk=400):
    """index of the point of A next to every point of B"""
    A = np.asarray(A, np.float32); B = np.asarray(B, np.float32); r = np.empty(len(B), int); a2 = (A*A).sum(1)
    for i in range(0, len(B), chunk): b = B[i:i+chunk]; r[i:i+chunk] = (a2[None]-2*b@A.T).argmin(1)
    return r

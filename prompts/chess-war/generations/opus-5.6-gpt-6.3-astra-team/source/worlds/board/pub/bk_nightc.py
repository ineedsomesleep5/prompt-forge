"""numbers of the night sea under the board in the entry of the king (1471-1542), shared by pano_n.py (renders its pictures) and bk_night.py (shows them)"""
import math, os
NZ = -45.; A, B = 1471, 1542                                                     # height of its tops, first and last frame
KEYS = [(1477, 1.08, 1.08, 2110), (1489, 1.17, 1.17, 2340), (1500, 1.24, 1.25, 2560), (1508, 1.37, 1.42, 2940), (1514, 1.39, 1.46, 2990), (1519, 1.35, 1.45, 2890), (1524, 1.35, 1.47, 2820), (1534, 1.25, 1.33, 2530)]          # frame of the lens place, margin x, margin y, rows of the picture
CUTS = [1483, 1495, 1504, 1511, 1517, 1522, 1528]; OV = 2                        # where one picture hands over to the next, +- frames
TOP = -9.; DIR = r"{{FOLDER}}\worlds\board\cache"               # above this angle (degrees) the old sea stands
def tans(i): f, mx, my, h = KEYS[i]; return .6*mx, .75*my, int(round(h*.8*mx/my/2))*2, h          # half width, half height (tangents), columns, rows
def pose():
    import gate, bk_king; p = gate.path(bk_king.CAM)
    def q(f): r = p(f); m = r[1].to_matrix(); return r[0].copy(), m.col[0].copy(), m.col[1].copy(), -m.col[2], r[1].copy()
    return q

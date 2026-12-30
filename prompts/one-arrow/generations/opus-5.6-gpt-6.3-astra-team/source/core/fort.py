"""ONE ARROW: the burning fortress and village, plain table (no Blender). Owner: WORLD, for FIRE.
FORT = [name, kind, x, y, turn (deg, 0 = long side faces -X = us), width (across our view), depth, wall height, storeys, ruin 0..1 (roof burnt open)]
base height = ground_z(x, y).  top(b) = height of the ridge above its base.  Everything is seen from -X, from 60-145 m away."""
FORT = [
    ("KEEP",   "keep",   150.,  6.0,   8, 13.0, 11.0, 3.6, 4, .35),
    ("TURRET1","keep",   143., -13.0,  -6, 6.5,  6.0, 3.4, 2, .75),
    ("TURRET2","keep",   141.,  25.0,  12, 6.0,  5.6, 3.2, 2, .30),
    ("GATE",   "gate",   136.,  2.5,   3, 9.0,  4.6, 4.0, 2, .55),
    ("HALL",   "house",  153., -9.5,   4, 15.0, 9.0, 3.8, 1, .85),
    ("STORE",  "house",  146.,  17.0,  -9, 9.0,  6.0, 3.2, 1, .60),
    ("TOWER1", "tower",  133., -20.5,   5, 3.0,  3.0, 9.0, 1, .20),
    ("TOWER2", "tower",  131.,  33.0,  -8, 3.0,  3.0, 8.0, 1, .90),
    ("HOUSE1", "thatch", 122., -31.0,  14, 8.0,  5.5, 1.9, 1, .80),
    ("HOUSE2", "thatch", 118., -41.0, -20, 7.0,  5.0, 1.8, 1, .25),
    ("HOUSE3", "thatch", 120.,  44.0,  17, 8.5,  5.8, 1.9, 1, .55),
    ("HOUSE4", "thatch", 126., 54.0,  -12, 7.0,  5.0, 1.8, 1, .15),
    ("HOUSE5", "thatch", 129., -52.0,   6, 7.5,  5.2, 1.9, 1, .95),
    ("HOUSE6", "thatch", 113.,  36.0,  35, 6.0,  4.6, 1.7, 1, .90)]
WALL = [(133, -26), (131.5, -16), (132, -6), (134, -2.6), None, (134, 7.6), (133, 16), (132, 27), (136, 37), (148, 42)]        # white clay wall with a small roof, burnt black in places
PALISADE = [(121, -24), (119.5, -14), (119, -5), None, (119, 7), (120, 18), (122, 29), (127, 38)]                    # pointed logs, gaps
def top(b):
    k, w, d, h, n = b[1], b[5], b[6], b[7], b[8]
    return {"keep": sum(h * .82 ** i + 1.0 for i in range(n)) + 2.4 * .75 ** (n - 1), "gate": 2 * h + 2.4, "house": h + d * .42, "thatch": h + d * .62, "tower": h + 2.6}[k]

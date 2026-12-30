"""FIRE's table: where every fire stands. Pure python. at = foot (x, y, z), h = flame height m, w = width m, watt = lamp, r = frames in which it can matter,
set = which simulation (work/FIRE/sets.py), off = seconds into it, yaw, scale."""
RANGE = (1, 864)
WIND = (-.35, 1.5, 0.)
FIRES = {
    "GREAT":   dict(kind="great", set="GREAT", at=(145., 5., 10.), h=22, w=42, watt=9.0e5, r=(1, 864), maxpx=2048),
    "HOUSE1":  dict(kind="house", set="HOUSE", at=(122, -31, None), yaw=14, off=.3, scale=1.2, h=7, w=7, watt=3.2e4, r=(1, 864), maxpx=900),
    "HOUSE5":  dict(kind="house", set="HOUSE_S", at=(129, -52, None), yaw=6, off=1.1, scale=1.05, h=5, w=6, watt=2.2e4, r=(1, 864), maxpx=900),
    "HOUSE6":  dict(kind="house", set="HOUSE", at=(113, 36, None), yaw=35, off=.0, scale=.9, h=6, w=6, watt=3.2e4, r=(1, 864), maxpx=900),
    "HOUSE3":  dict(kind="house", set="HOUSE_S", at=(120, 44, None), yaw=17, off=.2, scale=.95, h=5, w=6, watt=2e4, r=(1, 864), maxpx=900),
    "CART":    dict(kind="wood", set="CART", at=(48.2, 3.1, 0), yaw=12, h=2.6, w=1.8, watt=900, r=(150, 520)),
    "STAKES":  dict(kind="wood", set="STAKES", at=(49.5, -3.4, 0), yaw=-20, h=1.9, w=1.5, watt=500, r=(150, 520)),
    "MEL1":    dict(kind="wood", set="LOGS", at=(33.5, 9.5, 0), yaw=30, off=.0, h=2.4, w=1.7, watt=800, r=(97, 440)),
    "MEL2":    dict(kind="wood", set="LOGS2", at=(41.5, -8.0, 0), yaw=-10, off=.0, scale=.85, h=2.2, w=1.6, watt=600, r=(97, 480)),
    "MEL3":    dict(kind="wood", set="LOGS", at=(28.0, -13.0, 0), yaw=-35, off=.25, h=2.2, w=1.6, watt=700, r=(97, 400)),
    "MEL4":    dict(kind="wood", set="LOGS2", at=(45.5, 13.0, 0), yaw=25, off=.22, h=2.6, w=1.9, watt=800, r=(97, 520)),
    "FAR1":    dict(kind="wood", set="HEAP", at=(63.0, 24.0, 0), yaw=0, off=.0, scale=1.12, h=2.4, w=4.6, watt=1300, r=(97, 690)),      # burning cart with hay, broad and low, behind the split (f596-618)
    "FAR2":    dict(kind="wood", set="LOGS2", at=(66.0, -27.0, 0), yaw=15, off=.45, scale=1.1, h=2.8, w=2.2, watt=900, r=(97, 690)),
    "FAR3":    dict(kind="wood", set="CART", at=(92.0, 13.0, 0), yaw=160, off=.3, scale=1.2, h=3.2, w=2.4, watt=1500, r=(97, 864)),
    "FAR4":    dict(kind="wood", set="LOGS2", at=(97.0, -11.0, 0), yaw=-30, off=.1, scale=1.3, h=3.4, w=2.6, watt=1500, r=(97, 864)),
    "PAL1":    dict(kind="wood", set="STAKES", at=(120.3, -19.4, 0), yaw=4, off=.30, scale=2.3, h=4.2, w=3.2, watt=2200, r=(150, 864)),      # burning palisade
    "PAL2":    dict(kind="wood", set="STAKES", at=(119.2, 8.4, 0), yaw=-8, off=.12, scale=2.0, h=3.6, w=2.8, watt=1800, r=(150, 864)),
    "BACK1":   dict(kind="wood", set="LOGS", at=(-15.0, 7.5, 0), yaw=10, off=.1, scale=.85, h=1.9, w=1.4, watt=700, r=(1, 160)),
    "BACK2":   dict(kind="wood", set="LOGS2", at=(-21.0, -8.5, 0), yaw=-20, off=.3, scale=.9, h=2.1, w=1.5, watt=800, r=(1, 160)),
    "T1":      dict(kind="torch", set="TORCH", at=(-5.5, 2.2, 2.0), off=.0, h=.5, w=.22, watt=90, r=(1, 160)),
    "T2":      dict(kind="torch", set="TORCH", at=(-7.5, -2.6, 2.0), off=.2, h=.5, w=.22, watt=90, r=(1, 160)),
    "T3":      dict(kind="torch", set="TORCH", at=(-11., .9, 2.05), off=.4, h=.5, w=.22, watt=90, r=(1, 160)),
    "T4":      dict(kind="torch", set="TORCH", at=(9.0, 3.4, 2.35), off=.05, yaw=15, h=.5, w=.22, watt=230, r=(90, 290)),
    "T6":      dict(kind="torch", set="TORCH", at=(21.5, 3.6, 2.35), off=.45, h=.5, w=.22, watt=230, r=(90, 360)),
    "T9":      dict(kind="torch", set="TORCH", at=(15.4, -2.2, 2.25), off=.15, yaw=-10, h=.5, w=.22, watt=230, r=(200, 330)),      # carried by a runner (ARMY)
    "T10":     dict(kind="torch", set="TORCH", at=(8.6, -2.3, 2.25), off=.35, yaw=20, h=.5, w=.22, watt=230, r=(130, 230)),
    "T7":      dict(kind="torch", set="TORCH", at=(84.0, 3.2, 2.2), off=.1, h=.5, w=.22, watt=90, r=(500, 864)),
    "T8":      dict(kind="torch", set="TORCH", at=(86.5, -2.7, 2.2), off=.3, h=.5, w=.22, watt=90, r=(500, 864)),
}
BANNER = dict(x=52.0, w=.7, h=3.0, top=3.35, r=(300, 560))      # the burning banner across the path (B5, beats/B5.py)
def _z():
    import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ground import ground_z
    for n, d in FIRES.items():          # everything stands on WORLD's ground; torches: z was the height of the flame above it
        x, y, z = d["at"]; g = float(ground_z(x, y))
        if n != "GREAT": d["at"] = (x, y, round(g + (z or 0), 3)) if d["kind"] != "torch" else (x, y, round(g + z, 3))
_z()

"""the hanging, wind-filled banner on the world clock (same formula as cloth.py)"""
import numpy as np, ground
XC = 51.78; WL, W2 = -.66, .37; TOP, BOT = 3.35, .55
def noise(u, v, s, seed, o=4): return ground.fbm(u / s + 31.7 * seed, v / s - 12.3 * seed, seed, o)
def shape(yy, zz, t):
    a = np.clip((W2 - yy) / (W2 - WL), 0, 1); b = np.clip((TOP - zz) / (TOP - BOT), 0, 1); bel = np.sin(np.pi * np.clip(a * .92, 0, 1)) ** .8 * np.sin(np.pi * np.clip(b * .80 + .04, 0, 1)) ** .7
    x = -.115 * bel + .030 * np.sin(5.1 * zz + 7.5 * yy - 9 * t) * (a ** .7) * (.3 + b) + .016 * np.sin(13 * zz - 11 * yy - 14 * t + 1.3) * a * (.2 + b) + .017 * noise(yy + t * .6, zz, .16, 3) + .0055 * noise(yy + t, zz, .05, 4)
    d1, d2 = np.clip(TOP - zz, 0, 9), np.clip(W2 - yy, 0, 9); w1 = .35 * noise(yy, zz, .5, 6)      # folds hang from the ties: from the crossbar loops, from the pole ties, long diagonals between them
    x = x + .013 * np.cos(2 * np.pi * (yy + w1 * .25 - .02) / .1238) * np.exp(-d1 / .55) + .012 * np.cos(2 * np.pi * (zz + w1 * .3 - .60) / .30) * np.exp(-d2 / .20) + .011 * (np.abs(np.sin(7.3 * (zz * .55 + yy) + 2.2 * w1)) ** .6 - .6) * np.clip(d2 / .3, 0, 1) * np.clip(d1 / .5, 0, 1)
    return np.stack((XC + x - (.0), yy + .012 * np.sin(6 * zz - 6 * t) * a, zz + .010 * np.cos(9 * yy + 3 * t) * b), -1)

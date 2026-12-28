"""the suns of the film (unchanged), for my own light calculations: the two strongest of a frame + the light of the sky"""
import numpy as np
def sund(az, el): a, e = np.radians(az), np.radians(el); return np.array([np.sin(a)*np.cos(e), np.cos(a)*np.cos(e), np.sin(e)])
W_ = (1., .90, .76)
S = dict(A=(104, 36, (1, .955, .89), ((114, 11.), (263, 11.), (275, 0.))), rim=(34, 19, (1, .86, .66), ((114, 5.), (263, 5.), (275, 0.))), B=(-62, 38, W_, ((262, 0.), (272, 9.), (314, 9.), (330, 0.))), mouth=(5, 5.5, (1, .80, .58), ((264, 0.), (278, 3.6), (314, 3.6), (330, 0.))), C=(-48, 30, W_, ((314, 0.), (330, 8.), (357, 8.), (357.5, 0.))), Cf=(158, 27, (.86, .93, 1), ((306, 0.), (324, 3.2), (357, 3.2), (357.5, 0.))), D=(128, 36, (1, .95, .88), ((357.4, 0.), (358, 10.), (425, 10.))))
def get(f):
    """d1, E1, d2, E2 (colour x power), sky irradiance"""
    L = []
    for az, el, c, k in S.values(): p = np.interp(f, *zip(*k)); L.append((p, sund(az, el), p*np.array(c)))
    L.sort(key=lambda q: -q[0]); d = float(np.clip((f-171)/33., 0, 1)); d = d*d*(3-2*d); sky = np.array([3.2, 2.6, 1.8])*(1-d)+np.array([1.9, 2.1, 2.6])*d
    for p, v, e in L[2:]: sky = sky+e*.35
    return L[0][1], L[0][2], L[1][1], L[1][2], sky
def skycol(f):
    """radiance of the sky at the horizon and high up (read from the rendered sky)"""
    d = float(np.clip((f-171)/33., 0, 1)); d = d*d*(3-2*d); return np.array([.72, .55, .33])*(1-d)+np.array([.86, .60, .46])*d, np.array([1.12, .84, .47])*(1-d)+np.array([.24, .32, .47])*d

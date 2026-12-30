p = "seats/DECAY/wetmap.py"; s = open(p, encoding="utf8").read()
a = 'CH = [  # +Y band'; assert a in s and "LONG = " not in s
s = s.replace(a, '''# the long wet run of the protected frames (board/ref_2324, f276 to f560): escalators, tube bars and skylight as the low camera sees them
LONG = [[(7.6, -.7, .75), (8.8, -.5, .45), (9.6, -.35, .28), (10.6, -.1, .60), (12.0, .05, 1.05), (13.6, .05, .95), (14.7, -.1, .45), (15.7, .1, .22), (16.8, .2, .60), (18.0, .1, 1.0), (19.0, 0, 1.15), (20.4, -.15, .75), (21.4, -.2, .32), (22.5, -.05, .75), (23.8, .1, 1.2), (25.0, .05, 1.45), (26.2, -.1, 1.65), (27.6, 0, 1.6), (28.9, .1, 1.15), (29.4, .1, .7)],
        [(9.2, -4.0, .25), (10.2, -3.3, .75), (11.4, -2.6, .80), (12.4, -1.5, .30), (12.2, -.6, .25)], [(13.4, 3.5, .30), (14.6, 2.8, .85), (16.0, 2.2, .95), (17.3, 1.4, .45), (18.4, .6, .30)], [(17.6, -4.2, .15), (18.8, -3.6, .55), (20.2, -3.3, .75), (21.4, -2.6, .55), (22.6, -1.5, .20)], [(21.8, 3.6, .5), (23.0, 3.1, .6), (24.4, 2.4, .75), (25.6, 1.6, .5)]]
CH = LONG + [  # +Y band''')
b = 'G = np.clip(G, -.75, .8); np.save'; assert b in s
s = s.replace(b, '''gx, gy = np.meshgrid(-21 + (np.arange(G.shape[1]) + .5) / 20, -9.5 + (np.arange(G.shape[0]) + .5) / 20); G = np.maximum(G, np.where((gx > 7) & (gx < 29.6) & (np.abs(gy) < 3.4), .10, -9))      # the hero wide adds water, it never takes the long run away
G = np.clip(G, -.75, .8); np.save''')
open(p, "w", encoding="utf8").write(s)

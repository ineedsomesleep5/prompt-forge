"""brightness report of graded frames: measure.py img.. -> mean, share under 20, share over 220, colour families. Phone-size check at 480 px"""
import sys, cv2, numpy as np
for p in sys.argv[1:]:
    a = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB); a = cv2.resize(a, (480, 270), interpolation=cv2.INTER_AREA).astype(float); l = a @ [.2126, .7152, .0722]
    hsv = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2HSV); m = (hsv[..., 1] > 70) & (hsv[..., 2] > 45); h = hsv[..., 0][m] * 2; bins = dict(red=((345, 361), (0, 16)), amber=((16, 48),), yellowgreen=((48, 100),), green=((100, 160),), teal=((160, 195),), blue=((195, 250),), violet=((250, 290),), magenta=((290, 345),)); fam = {k: round(100 * sum(((h >= a0) & (h < b0)).sum() for a0, b0 in v) / l.size, 1) for k, v in bins.items()}
    low = l[150:260]; print(p.split("/")[-1], "mean %.0f" % l.mean(), "median %.0f" % np.median(l), "<20: %.0f%%" % (100 * (l < 20).mean()), ">220: %.1f%%" % (100 * (l > 220).mean()), "lower third p50 %.0f p80 %.0f" % (np.median(low), np.percentile(low, 80)), fam)

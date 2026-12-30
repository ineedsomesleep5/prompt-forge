p = "seats/DECAY/props.py"; L = open(p, encoding="utf8").read().split("\n")
i = next(k for k, l in enumerate(L) if l.startswith("def stroller")); j = next(k for k, l in enumerate(L) if l.startswith("def raffle"))
q = next(k for k in range(i, j) if L[k].lstrip().startswith("pipe(S, [w(.0, -.19")); L[q:j] = ['    pipe(S, [w(.0, -.19, .40), w(-.04, .19, .28)], .007, al); pipe(S, [w(.0, .19, .40), w(-.04, -.19, .28)], .007, al)', '    import props2; props2.seat(sys.modules[__name__], S, w, rot, cl, bk); reg("an empty stroller, one strap torn", (x, y, .5), 1.0, "umbrella fold, dust in the lap")']
i = next(k for k, l in enumerate(L) if "# umbrella, half open" in l); j = next(k for k, l in enumerate(L) if "# ---- CC0 models" in l); L[i:j] = ["    import props2; props2.umbrella(sys.modules[__name__], K, 24.6, -5.0, .9, r)"]
s = "\n".join(L)
for a, b in (("(.62, .59, .53), .35 + .55 * sun)", "(.52, .48, .41), .12 + .34 * sun)"),
             ("[(0, (.52, .10, .08)), (.2, (.60, .45, .10)), (.4, (.10, .26, .42)), (.6, (.14, .36, .14)), (.8, (.58, .52, .46)), (.95, (.50, .20, .36))]", "[(0, (.50, .055, .04)), (.2, (.62, .42, .05)), (.4, (.07, .20, .38)), (.55, (.10, .32, .09)), (.72, (.60, .56, .50)), (.86, (.55, .20, .04)), (.96, (.05, .04, .035))]"),
             ("gumballs bleached white toward the skylight", "colours faded on the skylight side"), ('(.50, .47, .40), .7, 0, .3)', '(.34, .32, .28), .8, 0, .55)'), ('(.32, .06, .07), .85, 0, .35)', '(.24, .05, .055), .9, 0, .6)')):
    assert a in s, a; s = s.replace(a, b)
open(p, "w", encoding="utf8").write(s); print("props edited")

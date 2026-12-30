f = open("fashion.py", encoding="utf8").read()
def rep(x, y):
    global f; assert f.count(x) == 1, (f.count(x), x); f = f.replace(x, y)
# the nearest one (plaid shirt, jeans) loses her head: neck cap with a steel pin
rep('hair=("dark", (.03, .02, .015), "short"), shoe=br, turn=(4, 2), seed=7, chip={"L": .032})', 'shoe=br, turn=(4, 2), seed=7, chip={"L": .032}, headless=True)')
# the skirt one at the back gets a head again, turned away with hair over the cheek; the loose head on the floor now belongs to the plaid one
rep('{"skirt": (skirt, 1)}, turn=(-24, 8), seed=10, headless=True, chip=', '{"skirt": (skirt, 1)}, hair=("dark", (.03, .02, .015), "bob", 1), turn=(-46, 9), seed=10, chip=')
i = f.index("    if headless: nk = d[\"neck\"];"); j = f.index("\n", i)
f = f[:i] + '''    if headless:                                                # turned steel cap a little proud of the neck, threaded pin, dust on top
        nk = d["neck"]; q_ = 1.17 if name == "D" else 1.0; cp_ = T((0, nk[1], nk[2] - .085)); g.lathe([(.0001, .013), (.034 * q_, .012), (.046 * q_, .007), (.0495 * q_, 0), (.0495 * q_, -.006), (.047 * q_, -.012)], CHR(), cp_, 28); g.lathe([(.0001, .050), (.0065, .049), (.0075, .046), (.0075, .012)], CHR(), cp_, 12)
        for z_ in np.arange(.018, .046, .0035): g.tube(neon.to3(neon.circle(0, 0, .0079, None, 0)), .0007, CHR(), cp_ @ T((0, 0, z_)), 3)''' + f[j:]
open("fashion.py", "w", encoding="utf8", newline="\n").write(f)

def ed(p, L):
    s = open(p, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
ed("work/WORLD/build_flakes.py", [("n.math('MULTIPLY_ADD', f, -.30, .58)", "n.math('MULTIPLY_ADD', f, -.30, .44)")])
ed("work/WORLD/build_props.py", [
 ("Z = .045 * np.abs(fbm(X * 4 + seed, Y * 5, seed, 3)) + .02 * fbm(X * 13, Y * 11, seed + 5, 2) + .02;", "Z = .11 * np.abs(fbm(X * 5 + seed + Y * 2, Y * 6 - X * 3, seed, 3)) ** .8 + .022 * fbm(X * 15, Y * 13, seed + 5, 3) + .012; e0 = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); Z = Z * np.clip(.25 + e0 / .10, 0, 1) - .030 * (1 - np.clip(e0 / .07, 0, 1)) - .035 * np.clip(fbm(X * 3.3, Y * 3.1, seed + 41, 2) * 2, 0, 1);"),
 ("(((1.1, .5), (.7, .45), (1.7, .6)))", "(((.62, .34), (.42, .30), (.95, .38)))"),
 ('"WP_rag": (.7, .5, .9)', '"WP_rag": (.38, .35, 1.)')])

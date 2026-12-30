a = open("art.py", encoding="utf8").read()
i = a.index("            d.polygon([rot(-.84,-.35)"); j = a.index("        return p.filter(ImageFilter.GaussianBlur(3.2))", i)
a = a[:i] + a[j:]                                              # no features: people only as silhouettes
x = "who=[(r.choice((22,34,60,120)),r.choice((205,190,150,216)),r.choice((40,80,170,225)),r.random()<.5) for _ in range(1+(r.random()<.5))]"; assert a.count(x) == 1
a = a.replace(x, "who=[(r.choice((26,34,48)),r.choice((66,74,84)),r.choice((30,44,58)),r.random()<.5) for _ in range(1+(r.random()<.5))]")
open("art.py", "w", encoding="utf8", newline="\n").write(a)

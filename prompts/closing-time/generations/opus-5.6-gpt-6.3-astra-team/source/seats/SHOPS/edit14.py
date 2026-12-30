p = r"{{FOLDER}}/seats/SHOPS/back.py"; t = open(p, encoding="utf8").read()
i = t.index("def cases(top):"); j = t.index("\ndef build(top, conc)"); c = t[i:j]
assert c.count(".sheet(.80, 1.20, at,") == 2 and c.count("R(0, 2.5 if i == 1 else 0, 0)") == 1
c = c.replace(".sheet(.80, 1.20, at,", ".sheet(.86, 1.28, at,").replace("R(0, 2.5 if i == 1 else 0, 0)", "R(0, 1.2 if i == 1 else 0, 0)")
open(p, "w", encoding="utf8").write(t[:i] + c + t[j:])

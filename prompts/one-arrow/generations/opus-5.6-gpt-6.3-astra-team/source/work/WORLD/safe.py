"""replace text in a live python file only if the result still parses: safe.py FILE OLD NEW [OLD NEW ...]"""
import sys, ast, os
p = sys.argv[1]; s = open(p, encoding="utf8").read()
for o, n in zip(sys.argv[2::2], sys.argv[3::2]):
    assert s.count(o) == 1, (s.count(o), o); s = s.replace(o, n)
ast.parse(s); t = p + ".wtmp"; open(t, "w", encoding="utf8").write(s); os.replace(t, p); print("ok", p)

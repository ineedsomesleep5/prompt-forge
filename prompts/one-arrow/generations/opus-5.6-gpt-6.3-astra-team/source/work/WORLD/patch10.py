p="work/WORLD/ground_sim.py"; s=open(p,encoding="utf-8").read()
a=s.index('_t = open("core/fire.py"'); b=s.index("def lone(")
s=s[:a]+'''import re; FIRES = [(float(m[1]), float(m[2]), float(re.search(r"w=([\\d.]+)", m[3])[1])) for m in re.finditer(r'kind="wood", at=\\(([-\\d.]+), ([-\\d.]+), [^)]*\\)(.*)', open("core/fire.py", encoding="utf-8").read())]; print(len(FIRES), "fires")
'''+s[b:]
open(p,"w",encoding="utf-8").write(s)

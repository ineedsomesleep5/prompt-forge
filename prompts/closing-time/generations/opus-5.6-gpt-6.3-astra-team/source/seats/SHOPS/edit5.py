b = open("body.py", encoding="utf8").read()
def rep(x, y):
    global b; assert b.count(x) == 1, (x, b.count(x)); b = b.replace(x, y)
rep("w = .195 if male else .168", "w = .180 if male else .150")
rep("(.050 * q, .046 * q, .052 * q)), .075)", "(.042 * q, .041 * q, .048 * q)), .070)")
rep("cone(p, S, E, .042 * q, .033 * q), .025)", "cone(p, S, E, .0355 * q, .0285 * q), .025)")
rep("cone(p, E, W, .034 * q, .0215 * q), .012)", "cone(p, E, W, .0290 * q, .0185 * q), .012)")
open("body.py", "w", encoding="utf8", newline="\n").write(b)
f = open("fashion.py", encoding="utf8").read(); x = '.93, .0245), (d["J_sho" + k], d["J_elb" + k], .22, .0445)'; assert f.count(x) == 1; f = f.replace(x, '.93, .0212), (d["J_sho" + k], d["J_elb" + k], .22, .0378)'); open("fashion.py", "w", encoding="utf8", newline="\n").write(f)

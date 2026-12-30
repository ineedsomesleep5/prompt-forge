import re
p = 'beats/B2.py'; s = open(p, encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
s = re.sub(r"(rod\(st, n, .*?'s', LN\(n, [\d.]+, [\d.]+\))(, \(15, 60\))?\)", lambda m: m.group(1) + (m.group(2) or '') + ", kind='hoar')", s); assert s.count("kind='hoar'") == 3
rep('st = M(\'ADD\', base,', "st = M('ADD', M('MULTIPLY', base, M('ADD', .35, M('MULTIPLY', rnd, 2.2))),")
rep('for kind, mats in (("grain",', 'for kind, mats in (("hoar", [ice("ARCHER_hoar_clear", (.93, .96, 1.), .12, .75, 1.5, 36.), ice("ARCHER_hoar_white", (.86, .90, .95), .35, .25, 1.1, 24.)]), ("grain",')
open(p, 'w', encoding='utf8').write(s)
p = 'work/ARCHER/bdraw.py'; s = open(p, encoding='utf8').read()
rep(".46, .74), R(M('ADD', cav", ".42, .68), R(M('ADD', cav"); rep("M('MULTIPLY', k0, .62)", "M('MULTIPLY', k0, .46)"); rep("M('ADD', q0, .10)", "M('ADD', q0, .13)")
open(p, 'w', encoding='utf8').write(s)

p = 'beats/B1.py'; s = open(p, encoding='utf8').read()
a = 'w.visible_diffuse = False;'; assert s.count(a) == 1
s = s.replace(a, 'S.key(w.data, "energy", {1: 5200., 45: 4200., 66: 1700.}); w.visible_diffuse = False;')      # stronger while the face is far out of focus: the glint is spread over a big disc
open(p, 'w', encoding='utf8').write(s)

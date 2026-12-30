p = 'beats/B1.py'; s = open(p, encoding='utf8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
rep('w = lamp(S, "GLINT", (3.1, -1.9, 1.95), (.1, .1, 1.62), .42, 420, (1, .72, .46))', 'w = lamp(S, "GLINT", (3.97, 1.50, .74), (.1, .1, 1.58), .8, 1500, (1, .72, .46))')
rep("    w.light_linking.receiver_collection = wc\n", "    w.light_linking.receiver_collection = wc; w.light_linking.blocker_collection = wc      # direction found by search: the brow lets the balls mirror only what lies below eye level, this spot is seen in every frame f1-108\n")
rep("size=.62", "size=1.0"); rep("mid = p + d * .20", "mid = p + d * .30")
open(p, 'w', encoding='utf8').write(s)

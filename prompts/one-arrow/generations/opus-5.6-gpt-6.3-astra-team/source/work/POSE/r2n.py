p = "work/POSE/look_soldier.py"; s = open(p, encoding="utf8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
rep("lace=HEMP, robe=BRICK, hakama=BROWN, hemp=HEMP, glove=BROWN, sash=RED,", "lace=HEMP, robe=(.044, .031, .023), hakama=BROWN, hemp=HEMP, glove=BROWN, sash=(.060, .034, .022),")
rep("robe=(.10, .075, .050), hakama=RED,", "robe=(.10, .075, .050), hakama=(.058, .023, .016),")
open(p, "w", encoding="utf8").write(s)

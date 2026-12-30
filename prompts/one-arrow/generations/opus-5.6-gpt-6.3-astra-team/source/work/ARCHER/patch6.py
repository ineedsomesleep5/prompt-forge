p = 'work/ARCHER/bdraw.py'; s = open(p, encoding='utf8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
rep("pelvis=(0, .0, .902)", "pelvis=(0, .0, .902 + float(opt('--up', .016)))")
rep("neck_to=(.02, -.052, 0)", "neck_to=(.02, -.046, float(opt('--neck', .012)))")
rep("3 - .5 * d + .6 * sh, 3)", "3 - .5 * d + .6 * sh, 3 + float(opt('--chin', 0)))")
rep("pv = Vector(o['pivot']); base = o.matrix_basis.copy(); o.rotation_mode = 'QUATERNION'", "pv = Vector(o['pivot']); base = o.matrix_basis.copy(); o.rotation_mode = 'QUATERNION'; low = Q.transposed() @ Vector((float(opt('--sodex', .015)), 0, -float(opt('--sodez', .022)))) if sd == 'L' else Vector()      # his left guard lies lower on the arm: the mouth of the mask stays free")
rep("o.matrix_basis = Matrix.Translation(pv) @ R @", "o.matrix_basis = Matrix.Translation(pv + low) @ R @")
open(p, 'w', encoding='utf8').write(s)

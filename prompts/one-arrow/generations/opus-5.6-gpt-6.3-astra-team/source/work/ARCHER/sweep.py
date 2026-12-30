import sys; sys.argv = [a for a in sys.argv]; sys.path.insert(0, 'work/ARCHER'); import bdraw as B, samurai
for hz in (-60, -45, -30, -14):
    B.HZ = hz; r = []
    for f in (106, 115, 130, 160): rep = []; D = samurai.solve(B.pose(f), rep); r.append(rep[0].split('wrist-bend')[1])
    print('HZ', hz, r, tuple(round(x, 2) for x in samurai.place_matrix(B.pose()) @ D['forearm.R'] @ samurai.J['forearm.R'][0]))

p = 'work/ARCHER/bdraw.py'; L = open(p, encoding='utf8').read().split('\n')
i = next(k for k, l in enumerate(L) if l.lstrip().startswith("X = (W @ D['head'])"))
assert 'rep = []; D = solve(pose(f), rep)' in L[i + 1]
L[i], L[i + 1] = L[i + 1], L[i].rstrip()
open(p, 'w', encoding='utf8').write('\n'.join(L))

"""film.py with archer B read from my repaired copy:  q.py gpu -- --python work/ASM/t_bfix.py -- <film.py args>"""
import sys, os; sys.path.insert(0, "core"); import film, shot
for C in {k for k in vars(shot).values() if isinstance(k, type)} | {k for k in vars(film).values() if isinstance(k, type)}:
    if "append" in vars(C):
        o = C.append; C.append = lambda S, b, c=None, o=o: o(S, "work/ASM/SAM_B_DRAW_fix.blend" if b.endswith("SAM_B_DRAW.blend") else b, c); print("PATCHED", C.__name__)
film.main()

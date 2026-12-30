import sys, time; sys.path.insert(0, "core"); from common import *; import film; t = time.time(); reset(); S = film.Film([600]); import snow, cProfile, pstats
pr = cProfile.Profile(); pr.enable(); D = snow.flakes(S); pr.disable(); print("FLAKES", {k: len(v) for k, v in D.items() if k.endswith("_p")}, round(time.time() - t, 1)); pstats.Stats(pr).sort_stats("cumtime").print_stats(8)

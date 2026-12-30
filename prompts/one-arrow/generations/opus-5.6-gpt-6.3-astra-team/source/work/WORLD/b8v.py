"""B8 with the storm: q.py gpu --gb 9 -- --python work/WORLD/b8v.py -- TAG frames spp scale"""
import sys, runpy; sys.argv = sys.argv[:sys.argv.index("--") + 1] + [args for args in sys.argv[sys.argv.index("--") + 1:]]
sys.path.insert(0, "work/WORLD"); runpy.run_path("work/WORLD/fv.py", run_name="__main__")

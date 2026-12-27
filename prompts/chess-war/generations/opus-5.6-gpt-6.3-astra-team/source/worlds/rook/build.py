"""ROOK world, published version. The snapshot of all modules lives in worlds/rook/pub. Builds worlds/rook/rook.blend. Owner: rook."""
import os, runpy, sys
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pub"); sys.path.insert(0, P)
runpy.run_path(os.path.join(P, "build_dev.py"), run_name="__main__")

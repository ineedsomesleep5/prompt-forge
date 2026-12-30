"""does all of B4 build with the new file, warnings, object count: b4build.py -- FILE frame"""
import sys, time; sys.path[:0] = ['core']; import film; from common import *
a = args(); film.FILE['B4'] = P(a[0]); fr = int(a[1]); t0 = time.time(); S = film.build([fr], None, {}, ["B4", "ARROW"], []); S.scene.frame_set(fr); print("BUILT %.0f s" % (time.time() - t0), len(S.made.get("B4", [])), "objects", sorted(o.name for o in S.made.get("B4", []))[:60]); print("WARNINGS", getattr(film, "WARNINGS", []))

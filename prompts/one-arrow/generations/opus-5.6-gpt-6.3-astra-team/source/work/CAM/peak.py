"""luminous power of each spark burst over ALL its frames: the fixed reference for the lamps (same in every section)"""
import sys; sys.path[:0] = ['core']; import film; from common import *
film.FILE['B4'] = P(args()[0]); out = {}
for sec in ((300, 460), (322, 413), (408, 486)):
    S = film.build([sec[0]], sec, {}, ["B4"], []); import sparks as SP
    for t in ("_X", "_Y", "_K"):
        L = [o for o in bpy.data.objects if o.name.startswith("SPARKS_L") and o.name.endswith(t)]; r = {}
        for f in (324, 334, 345, 367, 380, 390, 400, 410, 413, 420, 430, 440):
            if sec[0] <= f <= sec[1]: S.scene.frame_set(f); r[f] = round(sum(o.data.energy for o in L), 3)
        print("PEAK", sec, t, len(L), r, getattr(SP, "_cam_lum", None) and {k: float(max(v)) for k, v in SP._cam_lum.items()}, flush=True)

"""Hokusai's outline as a cut through the wave (x from the crest line, z up, for a wave of height 1), trough -> face -> hollow -> tip -> back; c = 1 full hook .. 0 plain wave"""
import numpy as np
from wv_num import catmull
HOOK = np.array([(.75, 0), (.42, .035), (.23, .13), (.125, .27), (.09, .42), (.135, .57), (.24, .69), (.36, .725), (.455, .66), (.505, .545), (.525, .42),      # face, hollow, roof, inner side of the lip, tip
                 (.545, .425), (.555, .55), (.525, .69), (.44, .83), (.30, .94), (.12, .995), (-.08, .99), (-.30, .87), (-.56, .62), (-.86, .33), (-1.25, .11), (-1.75, 0)], float)
PLAIN = np.array([(.95, 0), (.60, .06), (.42, .16), (.30, .29), (.21, .43), (.15, .56), (.11, .69), (.08, .80), (.055, .89), (.035, .955), (.015, .99),
                  (0., 1.), (-.02, .995), (-.05, .985), (-.10, .96), (-.17, .91), (-.27, .83), (-.40, .71), (-.55, .56), (-.75, .39), (-1.0, .22), (-1.35, .08), (-1.75, 0)], float)
START = np.array([(.75, 0), (.42, .035), (.23, .13), (.125, .27), (.09, .42), (.125, .57), (.21, .69), (.31, .745), (.40, .755), (.465, .725), (.51, .675),      # the lip 1.7 s earlier: thin, on its way over
                  (.525, .685), (.505, .745), (.45, .81), (.37, .875), (.25, .945), (.10, .995), (-.08, .99), (-.30, .87), (-.56, .62), (-.86, .33), (-1.25, .11), (-1.75, 0)], float)
U = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(HOOK, axis=0).T))]); U /= U[-1]; UT = U[10]
def cut(c, HOOK=HOOK):
    P = HOOK*c+PLAIN*(1-c); q = np.concatenate([np.linspace(0, U[10], 420), np.linspace(U[11], 1, 480)]); return catmull(U, P, q)
def sect(H, c, x0, wx=1.):
    """same order as gw.section: from the back of the wave to the trough in front of it"""
    return (cut(np.clip(c, 0, 1), START)*[H*wx, H]+[x0, 0])[::-1]

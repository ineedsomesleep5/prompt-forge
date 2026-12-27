"""When is the film finished?  python director/eta.py [lanes]    measured seconds per picture (finals first, else the 1440x1800 tests) x missing pictures / lanes + 12 % for loading and tests in between"""
import os, re, sys, glob, datetime, statistics as st
R = "{{FOLDER}}"; os.chdir(R); W = dict(board=(1, 150), pawn=(151, 420), knight=(421, 690), rook=(691, 930), bishop=(931, 1200), queen=(1201, 1500), king=(1501, 1800))
EST = dict(board=11.5, pawn=12.5, knight=17, rook=14, bishop=14, queen=8.5, king=6); wo = lambda f: next(w for w, (a, b) in W.items() if a <= f <= b); T = {w: [] for w in W}
for lf in glob.glob("director/work/final_chess-*.log"):
    for m in re.finditer(r"^FRAME (\d+) ([\d.]+)s 1440x1800 .*?final/frames", open(lf, encoding="utf8", errors="replace").read(), re.M): T[wo(int(m[1]))].append(float(m[2]))
ready = dict(l.split()[:2] for l in open("final/ready.txt") if l.strip()); lanes = int(sys.argv[1]) if len(sys.argv) > 1 else 2; s = 0; out = []
for w, (a, b) in W.items():
    f = sum(not os.path.exists(f"final/frames/f_{n:04d}.png") for n in range(a, b+1)); p = 0 if w == "board" else sum(not os.path.exists(f"final/plates/{w}/p_{n:04d}.exr") for n in range(a-30, a))
    k = len(T[w]); t = st.mean(T[w]) if k >= 30 else EST[w]; s += (f+p*.7)*t; out.append(f"{w} {b-a+1-f}/{b-a+1} ({t:.1f} s{'' if k >= 30 else ' est.'}, {ready.get(w, 'not frozen')})")
h = s*1.12/3600/lanes; e = datetime.datetime.now()+datetime.timedelta(hours=h); print("ETA %s with %d lanes (%.1f h left; alarm after 07:00) | " % (e.strftime("%H:%M"), lanes, h)+" | ".join(out))

r"""Running check over the final frames and plates that exist SO FAR (no GPU).  python director/fcheck.py [--dir final/frames] [--grey] [--all]
Every new file once: readable, size, black, pink (missing picture), nearly empty; then against its neighbours: frozen pair, brightness pop, jump; with the grey-box of the same frame (odd frames): does the final show the same picture?
Remembers measured files in director/work/fcheck.pkl (name + time), so a repeat takes seconds. Exit code 1 if something looks wrong."""
import os, sys, re, glob, pickle, argparse, collections, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
R = "{{FOLDER}}"; a = argparse.ArgumentParser(); a.add_argument("--dir", default="final/frames"); a.add_argument("--all", action="store_true"); o = a.parse_args(); os.chdir(R)
SZ = tuple(map(int, open("final/size.txt").read().strip().split("x"))); C = "director/work/fcheck.pkl"
try: mem = {} if o.all else pickle.load(open(C, "rb"))
except Exception: mem = {}
RANGE = dict(board=(1, 150), pawn=(151, 420), knight=(421, 690), rook=(691, 930), bishop=(931, 1200), queen=(1201, 1500), king=(1501, 1800)); W = lambda f: next(w for w, (x, y) in RANGE.items() if x <= f <= y)
def one(p):
    k = (p, os.path.getmtime(p))
    if k in mem: return p, mem[k]
    try: im = Image.open(p); im.load(); r = (im.size, np.asarray(im.convert("RGB").resize((108, 135), Image.BOX), np.float32).astype(np.uint8))
    except Exception as e: r = (None, str(e)[:90])
    mem[k] = r; return p, r
num = lambda p: int(re.search(r"_(\d+)\.png$", p)[1]); bad = 0; F = {}; new = 0; n0 = len(mem)
fs = sorted(glob.glob(o.dir+"/f_*.png")); pl = sorted(glob.glob("final/plates/*/p_*.png"))
with ThreadPoolExecutor(8) as ex: res = dict(ex.map(one, fs+pl)); gr = dict(ex.map(one, [q for q in (f"worlds/{W(num(p))}/grey/f_{num(p):04d}.png" for p in fs) if os.path.exists(q)]))
def say(*x):
    global bad; bad += 1; print(*x)
for p in fs+pl:
    s, g = res[p]
    if s is None: say("DAMAGED", p, g); continue
    if s != SZ: say("WRONG SIZE", p, s)
    m = g.astype(float); pink = ((m[..., 0] > 200) & (m[..., 2] > 200) & (m[..., 1] < 60)).mean()
    if m.mean() < 12: say("NEARLY BLACK", p, "%.1f" % m.mean())
    if pink > .002: say("PINK (missing picture)", p, "%.1f %%" % (100*pink))
    if m.std() < 6: say("NEARLY EMPTY", p, "%.1f" % m.std())
    if p in fs: F[num(p)] = m
n = sorted(F); d = {f: abs(F[f]-F[f-1]).mean() for f in n if f-1 in F}; L = {f: F[f].mean() for f in n}
for f, v in d.items():
    if v < .15: say("FROZEN PAIR", f-1, f, "%.2f" % v)
    q = [d[k] for k in range(f-3, f+4) if k != f and k in d]
    if len(q) >= 3 and v > 3*np.median(q)+6: say("JUMP into", f, "%.1f against %.1f around it" % (v, np.median(q)))
    if f+1 in L and abs(L[f]-L[f-1]) > 8 and abs(L[f]-L[f+1]) > 8 and abs(L[f-1]-L[f+1]) < 4: say("BRIGHTNESS POP", f, "%.0f %.0f %.0f" % (L[f-1], L[f], L[f+1]))
G = collections.defaultdict(list)
for q, (s, g) in gr.items():
    if s and num(q) in F: G[W(num(q))].append((abs(F[num(q)]-g).mean(), num(q)))
for w, v in G.items():
    v.sort(); md = np.median([x for x, _ in v]); print("against the grey-box %-7s %3d frames, median %.1f, worst %s" % (w, len(v), md, ", ".join("%d: %.1f" % (f, x) for x, f in v[-3:][::-1])))
pickle.dump({k: v for k, v in mem.items() if os.path.exists(k[0])}, open(C, "wb"))
c = collections.Counter(W(f) for f in n); print("FCHECK", len(n), "of 1800 frames", dict(c), "|", len(pl), "plates | newly read", len(mem)-n0, "| problems:", bad); sys.exit(1 if bad else 0)

"""locked/<sec>_rN.blend that is byte for byte the same as scenes/<sec>.blend becomes a hard link to it (no space). film.py replaces scenes with os.replace, so a locked file can never change through the link."""
import glob, os, hashlib
H = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest(); g = 0
for l in glob.glob("render/locked/R*_r*.blend"):
    s = f"render/scenes/{os.path.basename(l)[:3]}.blend"
    if not os.path.exists(s) or os.path.samefile(l, s) or os.path.getsize(l) != os.path.getsize(s) or H(l) != H(s): continue
    t = l + ".lnk"; os.link(s, t)
    try: os.replace(t, l); g += os.path.getsize(s); print("linked", l)
    except OSError as e: os.remove(t); print("busy", l, e)
print(f"{g/2**30:.1f} GB freed")

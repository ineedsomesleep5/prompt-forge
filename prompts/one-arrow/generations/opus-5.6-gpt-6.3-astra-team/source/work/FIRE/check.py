"""reads every baked card completely: finds broken or cut-off files.  check.py [folder ...]"""
import sys, glob, os, json, struct, zlib; from concurrent.futures import ThreadPoolExecutor
def one(p):
    """structure + every compressed block decodes to its full length"""
    try:
        b = open(p, "rb").read(); i = 8; A = {}
        while b[i]: e = b.index(0, i); n = b[i:e].decode(); i = e + 1; e = b.index(0, i); i = e + 1; l = struct.unpack("<i", b[i:i + 4])[0]; A[n] = b[i + 4:i + 4 + l]; i += 4 + l
        i += 1; x0, y0, x1, y1 = struct.unpack("<iiii", A["dataWindow"]); w, h = x1 + 1, y1 + 1; nb = (h + 15) // 16
        for k, o in enumerate(struct.unpack("<%dQ" % nb, b[i:i + 8 * nb])):
            y, l = struct.unpack("<ii", b[o:o + 8]); raw = min(16, h - y) * 8 * w; d = b[o + 8:o + 8 + l]
            if y != k * 16 or len(d) != l or (l < raw and len(zlib.decompress(d)) != raw): return f"{p} block {k}"
        return None
    except Exception as e: return f"{p} {type(e).__name__}"
if __name__ == "__main__":
    F = [p for d in (sys.argv[1:] or [x for x in os.listdir("cache/FIRE") if x != "banner_t"]) for p in glob.glob(f"cache/FIRE/{d}/*.exr")]
    with ThreadPoolExecutor(8) as ex: bad = [b for b in ex.map(one, F) if b]
    miss = []
    for d in os.listdir("cache/FIRE"):
        p = f"cache/FIRE/{d}/cards.json"
        if d.startswith("banner") or not os.path.exists(p): continue
        for s, fr in json.load(open(p)).items(): miss += [f"{d}/s{s}_{f}" for f in range(min(map(int, fr)), max(map(int, fr)) + 1) if not os.path.exists(f"cache/FIRE/{d}/s{s}_{f:04d}.exr")]
    print(len(F), "files,", len(bad), "broken", bad[:10], "missing", len(miss), miss[:5])

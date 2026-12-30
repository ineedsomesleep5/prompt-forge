"""second set of the print atlases with invented names only. Writes tex/*_names.png (never the originals) and proves that nothing but the words differs.
VELVET STATIC and ALPENTAL are real. The 72 album and tape titles were pairs of everyday words, so their first word becomes an invented one."""
import sys, json, math, numpy as np; sys.path.insert(0, r"{{FOLDER}}/seats/SHOPS")
import art
from PIL import Image
FULL = {"VELVET STATIC": "CORDUROY STATIC", "ALPENTAL": "STENNICKTAL"}
W = dict(zip("COLD HARBOR PIANO CASINO MOTH TIDAL VELVET PAPER ECHO LEMON RADIO GRANITE HOLLOW SUNDAY MARBLE NEON TIN COPPER WINTER ORBITAL".split(),
             "STENNICK MARROWBY PELLTON CAVEROCK OSKERBY TOLLIVANT VOSKELLY PELLOWICK EDDERLOW LORRIMAY RENNICOTT GRENDLEBY HOLLOWAIN SUNDERMOSS MIRABLOW NESSLEROW TANSWICK COPPERLOW WENDLEFORD ORLENDALE".split()))
def new(t):
    for a, b in FULL.items(): t = t.replace(a, b)
    p = t.split()
    return f"{W[p[0]]} {p[1]}" if len(p) == 2 and p[0] in W and p[1] in art.A2 else t
if __name__ == "__main__":
    which = sys.argv[1]; put0 = art.put; art.put = lambda d, t, *a, **k: put0(d, new(t), *a, **k)
    def pack(items, cw, ch, cols, name, bg=(40, 36, 32)):
        im = Image.new("RGB", (cw * cols, ch * math.ceil(len(items) / cols)), bg)
        for i, (n, p) in enumerate(items): im.paste(p.resize((cw, ch), Image.LANCZOS) if p.size != (cw, ch) else p, (i % cols * cw, i // cols * ch))
        A = Image.open(f"{art.HERE}/tex/{name}.png").convert("RGB"); assert A.size == im.size, (name, A.size, im.size)
        D = np.abs(np.asarray(A, int) - np.asarray(im, int)).max(2); y, x = np.nonzero(D > 0)
        if len(x):
            im.save(f"{art.HERE}/tex/{name}_names.png"); T = {}
            for a, b in zip(x, y): k = int(b) // ch * cols + int(a) // cw; u, v = a % cw / cw, b % ch / ch; q = T.setdefault(k, [1, 0, 1, 0]); q[0] = min(q[0], u); q[1] = max(q[1], u); q[2] = min(q[2], v); q[3] = max(q[3], v)
            print(name, im.size, "changed %.2f %% of pixels, %d of %d tiles" % (100 * len(x) / D.size, len(T), len(items))); print("  lowest changed line per tile (0 top, 1 bottom): max %.3f" % max(q[3] for q in T.values()), [items[k][0] for k in sorted(T)][:12])
        else: print(name, "no change")
        return im
    art.pack = pack; {"posters": art.posters, "small": art.small}[which]()

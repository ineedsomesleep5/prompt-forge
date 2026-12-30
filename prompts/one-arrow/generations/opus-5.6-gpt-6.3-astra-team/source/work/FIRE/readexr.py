import struct, zlib, numpy as np
def read(p):
    b = open(p, "rb").read(); i = 8; A = {}
    while b[i]:
        e = b.index(0, i); n = b[i:e].decode(); i = e + 1; e = b.index(0, i); i = e + 1; l = struct.unpack("<i", b[i:i + 4])[0]; A[n] = b[i + 4:i + 4 + l]; i += 4 + l
    i += 1; x0, y0, x1, y1 = struct.unpack("<iiii", A["dataWindow"]); w, h = x1 + 1, y1 + 1; nb = (h + 15) // 16; off = struct.unpack("<%dQ" % nb, b[i:i + 8 * nb]); O = np.zeros((h, 4, w), np.float16)
    for o in off:
        y, l = struct.unpack("<ii", b[o:o + 8]); n = min(16, h - y); d = b[o + 8:o + 8 + l]; raw = n * 4 * w * 2
        if l < raw: t = np.frombuffer(zlib.decompress(d), np.uint8).astype(np.int64); t[1:] -= 128; t = (np.cumsum(t) & 255).astype(np.uint8); r = np.empty(raw, np.uint8); k = (raw + 1) // 2; r[0::2] = t[:k]; r[1::2] = t[k:]
        else: r = np.frombuffer(d, np.uint8)
        O[y:y + n] = np.frombuffer(r.tobytes(), np.float16).reshape(n, 4, w)
    return O.transpose(0, 2, 1)[..., [3, 2, 1, 0]].astype(np.float32)      # stored A B G R -> R G B A

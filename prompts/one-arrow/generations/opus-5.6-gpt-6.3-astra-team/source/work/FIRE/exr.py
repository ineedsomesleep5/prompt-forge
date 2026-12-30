"""tiny half-float EXR writer (ZIP, 16-line blocks). write(path, HxWxC float array, names)"""
import numpy as np, struct, zlib
def write(path, a, names="RGBA", level=2):
    a = np.asarray(a); h, w, c = a.shape; a = a.astype(np.float16); order = sorted(range(c), key=lambda i: names[i])
    def attr(n, t, d): return n.encode() + b"\0" + t.encode() + b"\0" + struct.pack("<i", len(d)) + d
    ch = b"".join(names[i].encode() + b"\0" + struct.pack("<iBBBBii", 1, 0, 0, 0, 0, 1, 1) for i in order) + b"\0"; box = struct.pack("<iiii", 0, 0, w - 1, h - 1)
    hd = struct.pack("<ii", 20000630, 2) + attr("channels", "chlist", ch) + attr("compression", "compression", b"\3") + attr("dataWindow", "box2i", box) + attr("displayWindow", "box2i", box) + attr("lineOrder", "lineOrder", b"\0") + attr("pixelAspectRatio", "float", struct.pack("<f", 1)) + attr("screenWindowCenter", "v2f", struct.pack("<ff", 0, 0)) + attr("screenWindowWidth", "float", struct.pack("<f", 1)) + b"\0"
    pl = a[:, :, order].transpose(0, 2, 1).copy(); out = []; nb = (h + 15) // 16
    for b in range(nb):
        raw = pl[b * 16:b * 16 + 16].tobytes(); r = np.frombuffer(raw, np.uint8); t = np.concatenate((r[0::2], r[1::2])).astype(np.int16); d = t.copy(); d[1:] = t[1:] - t[:-1] + 128; z = zlib.compress((d & 255).astype(np.uint8).tobytes(), level)
        if len(z) >= len(raw): z = raw
        out.append(struct.pack("<ii", b * 16, len(z)) + z)
    off = len(hd) + 8 * nb; tab = []
    for o in out: tab.append(off); off += len(o)
    import os, time; tmp = f"{path}.{os.getpid()}.tmp"          # whole file or nothing: renders may be reading the old one
    with open(tmp, "wb") as f: f.write(hd); f.write(struct.pack("<%dQ" % nb, *tab)); [f.write(o) for o in out]
    for i in range(80):
        try: os.replace(tmp, path); return
        except PermissionError: time.sleep(.05 + .01 * i)
    raise PermissionError(path)
def read(path):
    """our own files back -> HxWx(channels in name order: A B G R)"""
    b = open(path, "rb").read(); i = 8; A = {}
    while b[i]: e = b.index(0, i); n = b[i:e].decode(); i = e + 1; e = b.index(0, i); i = e + 1; l = struct.unpack("<i", b[i:i + 4])[0]; A[n] = b[i + 4:i + 4 + l]; i += 4 + l
    i += 1; _, _, x1, y1 = struct.unpack("<iiii", A["dataWindow"]); w, h = x1 + 1, y1 + 1; nb = (h + 15) // 16; c = (len(A["channels"]) - 1) // 18; out = np.empty((h, c, w), np.float16)
    for k, o in enumerate(struct.unpack("<%dQ" % nb, b[i:i + 8 * nb])):
        y, l = struct.unpack("<ii", b[o:o + 8]); m = min(16, h - y); raw = m * 2 * c * w; d = b[o + 8:o + 8 + l]
        if l < raw: t = np.frombuffer(zlib.decompress(d), np.uint8); r = (np.cumsum(t.astype(np.int64) - 128) + 128).astype(np.uint8); q = (raw + 1) // 2; u = np.empty(raw, np.uint8); u[0::2] = r[:q]; u[1::2] = r[q:]; d = u.tobytes()
        out[y:y + m] = np.frombuffer(d, np.float16).reshape(m, c, w)
    return out.transpose(0, 2, 1).astype(np.float32)

"""tiny EXR writer: uncompressed scanlines, half float, channels as given (dict name -> HxW, top row first)"""
import numpy as np, struct
def write(path, ch):
    names = sorted(ch); H, W = ch[names[0]].shape; at = lambda n, t, d: n.encode()+b"\0"+t.encode()+b"\0"+struct.pack("<i", len(d))+d
    cl = b"".join(n.encode()+b"\0"+struct.pack("<iB3xii", 1, 0, 1, 1) for n in names)+b"\0"; box = struct.pack("<4i", 0, 0, W-1, H-1)
    h = struct.pack("<ii", 20000630, 2)+at("channels", "chlist", cl)+at("compression", "compression", b"\0")+at("dataWindow", "box2i", box)+at("displayWindow", "box2i", box)+at("lineOrder", "lineOrder", b"\0")+at("pixelAspectRatio", "float", struct.pack("<f", 1))+at("screenWindowCenter", "v2f", struct.pack("<2f", 0, 0))+at("screenWindowWidth", "float", struct.pack("<f", 1))+b"\0"
    n = W*2*len(names); off = len(h)+8*H; rows = np.stack([np.asarray(ch[k], np.float16) for k in names], 1)          # H x C x W
    with open(path, "wb") as f:
        f.write(h); f.write((off+np.arange(H, dtype=np.uint64)*(n+8)).astype("<u8").tobytes()); a = np.empty(H, dtype=[("y", "<i4"), ("n", "<i4"), ("d", "V%d" % n)]); a["y"] = np.arange(H); a["n"] = n; a["d"] = np.frombuffer(rows.astype("<f2").tobytes(), dtype="V%d" % n); f.write(a.tobytes())

"""exr_half.py names... : cache/NAME.npy (half, highest line first) -> cache/NAME_h.exr (half, ZIP), a third of the size of Blender's full-float file, same picture"""
import sys, struct, zlib, os, numpy as np
from concurrent.futures import ThreadPoolExecutor as T
D = "{{FOLDER}}/worlds/board/cache/"
def at(n, t, v): return n.encode()+b"\0"+t.encode()+b"\0"+struct.pack("<i", len(v))+v
def block(a):
    raw = a.transpose(0, 2, 1).tobytes(); b = np.frombuffer(raw, np.uint8); r = np.concatenate([b[0::2], b[1::2]]).astype(np.int16); d = r.copy(); d[1:] = r[1:]-r[:-1]+128; z = zlib.compress((d & 255).astype(np.uint8).tobytes(), 4); return z if len(z) < len(raw) else raw
def write(p, a):
    h, w = a.shape[:2]; a = a[:, :, [3, 2, 1, 0]].astype("<f2"); ch = b"".join(c+b"\0"+struct.pack("<iBBBBii", 1, 0, 0, 0, 0, 1, 1) for c in (b"A", b"B", b"G", b"R"))+b"\0"; box = struct.pack("<iiii", 0, 0, w-1, h-1)
    H = struct.pack("<ii", 20000630, 2)+at("channels", "chlist", ch)+at("compression", "compression", b"\3")+at("dataWindow", "box2i", box)+at("displayWindow", "box2i", box)+at("lineOrder", "lineOrder", b"\0")+at("pixelAspectRatio", "float", struct.pack("<f", 1))+at("screenWindowCenter", "v2f", struct.pack("<ff", 0, 0))+at("screenWindowWidth", "float", struct.pack("<f", 1))+b"\0"
    with T(6) as ex: Z = list(ex.map(block, [a[y:y+16] for y in range(0, h, 16)]))
    o = len(H)+8*len(Z); off = []
    for z in Z: off.append(o); o += 8+len(z)
    with open(p, "wb") as f:
        f.write(H); f.write(struct.pack("<%dQ" % len(Z), *off))
        for i, z in enumerate(Z): f.write(struct.pack("<ii", i*16, len(z))); f.write(z)
if __name__ == "__main__":
    os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
    for n in sys.argv[1:]:
        a = np.load(D+n+".npy")
        if a.ndim != 3: print(n, "shape", a.shape); continue
        write(D+n+"_h.exr", a); s = "%s %s %.0f -> %.0f MB" % (n, a.shape, os.path.getsize(D+n+".exr")/1e6, os.path.getsize(D+n+"_h.exr")/1e6)
        try:
            import cv2; x = cv2.imread(D+n+".exr", cv2.IMREAD_UNCHANGED); y = cv2.imread(D+n+"_h.exr", cv2.IMREAD_UNCHANGED); d = np.abs(x-y); s += " | read back: largest difference %.5f at a largest value of %.2f, mean %.7f" % (d.max(), x.max(), d.mean())
        except Exception as e: s += " | not compared: %s" % e
        print(s, flush=True)

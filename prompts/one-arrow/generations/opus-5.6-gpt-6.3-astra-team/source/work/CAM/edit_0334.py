"""ONE ARROW edit (CAM): graded frames of all sections -> one film + sound.  venv/Scripts/python.exe post/edit.py [--sections render/sections.json] [--in DIR] [--out render/ONE_ARROW] [--audio sound/one_arrow_mix.wav] [--preview]
sections.json: [{"name":"S1","a":1,"b":104,"dir":"render/S1/png"}, ...] with a..b = frames rendered (neighbours overlap a few frames: cross-faded there, linear light). --in DIR = one folder that holds every frame.
File names: any name whose LAST number is the film frame. 847..864 = black. Missing frames stop the edit (--holes = repeat the previous frame and list them).
Writes OUT_master.mov (ProRes 422 HQ, PCM) and OUT.mp4 (H.264 high, crf 14, bt709 tags, AAC 384k, faststart)."""
import os, sys, re, json, glob, argparse, subprocess
import numpy as np, cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, "core"); import path
N = path.N; BLACK = path.EV["black"]
def index(d):
    r = {}
    for f in glob.glob(os.path.join(d, "*.png")) + glob.glob(os.path.join(d, "*.jpg")):
        n = re.findall(r"\d+", os.path.splitext(os.path.basename(f))[0])
        if n: r[int(n[-1])] = f
    return r
def lin(i): return (i.astype(np.float32) / (65535. if i.dtype == np.uint16 else 255.)) ** 2.2
def main():
    p = argparse.ArgumentParser(); p.add_argument("--sections", default="render/sections.json"); p.add_argument("--in", dest="i"); p.add_argument("--out", default="render/ONE_ARROW"); p.add_argument("--audio", default="sound/one_arrow_mix.wav"); p.add_argument("--holes", action="store_true"); p.add_argument("--preview", action="store_true"); p.add_argument("--size")
    a = p.parse_args(); sec = [dict(name="ALL", a=1, b=N, dir=a.i)] if a.i else json.load(open(a.sections)); sec.sort(key=lambda s: s["a"]); idx = [index(s["dir"]) for s in sec]; plan = []; miss = []
    for f in range(1, BLACK):
        c = [(k, idx[k][f]) for k, s in enumerate(sec) if s["a"] <= f <= s["b"] and f in idx[k]]
        if not c: miss.append(f); plan.append(plan[-1] if plan else None); continue
        if len(c) == 1: plan.append([(c[0][1], 1.)]); continue
        (k, p0), (l, p1) = c[-2:]; lo, hi = sec[l]["a"], sec[k]["b"]; u = (f - lo + 1) / (hi - lo + 2); u = u * u * (3 - 2 * u); plan.append([(p0, 1 - u), (p1, u)])
    if miss: print("MISSING", len(miss), miss[:40]); (None if a.holes else sys.exit(1))
    if plan[0] is None: plan[0] = next(x for x in plan if x)
    im = cv2.imread(plan[0][0][0], -1); h, w = im.shape[:2]
    if a.size: w, h = map(int, a.size.split("x"))
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True); au = ["-i", a.audio] if os.path.exists(a.audio) else []; dur = N / path.FPS
    vin = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr48le", "-s", f"{w}x{h}", "-r", str(path.FPS), "-i", "-"] + au
    cs = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]; vf = ["-vf", "scale=out_color_matrix=bt709:out_range=tv"]; outs = []
    if not a.preview: outs += ["-map", "0:v"] + (["-map", "1:a", "-c:a", "pcm_s24le"] if au else []) + ["-t", f"{dur}", *vf, "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", *cs, a.out + "_master.mov"]
    outs += ["-map", "0:v"] + (["-map", "1:a", "-c:a", "aac", "-b:a", "384k", "-ar", "48000"] if au else []) + ["-t", f"{dur}", *vf, "-c:v", "libx264", "-preset", "slow" if not a.preview else "veryfast", "-crf", "14" if not a.preview else "20", "-profile:v", "high", "-pix_fmt", "yuv420p", "-x264-params", "keyint=24:colorprim=bt709:transfer=bt709:colormatrix=bt709", *cs, "-movflags", "+faststart", a.out + ".mp4"]
    P = subprocess.Popen(vin + outs, stdin=subprocess.PIPE); last = (None, None)
    for x in plan:
        if x == last[0]: P.stdin.write(last[1]); continue
        r = 0
        for f, u in x: q = cv2.imread(f, -1); q = q[..., :3]; q = q if q.shape[:2] == (h, w) else cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA if q.shape[1] > w else cv2.INTER_CUBIC); r = r + (lin(q) * u if len(x) > 1 else q)
        b = (np.clip(r, 0, 1) ** (1 / 2.2) * 65535 + .5).astype('<u2') if len(x) > 1 else (r.astype('<u2') if r.dtype == np.uint16 else r.astype('<u2') * 257); b = b.tobytes(); last = (x, b); P.stdin.write(b)
    z = bytes(w * h * 6)
    for _ in range(N - BLACK + 1): P.stdin.write(z)
    P.stdin.close(); rc = P.wait(); print("EDIT", rc, a.out, f"{w}x{h}", "sections", [s["name"] for s in sec], "blended frames", sum(len(x) > 1 for x in plan)); sys.exit(rc)
if __name__ == "__main__": main()

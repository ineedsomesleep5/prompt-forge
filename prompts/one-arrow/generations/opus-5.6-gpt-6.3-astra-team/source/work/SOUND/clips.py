"""Use ASM's full-rate section movies when they become available.
Blend the overlapping ranges in linear light as in post/edit.py. The two
part-rate sections still come from the numbered preview PNGs.
"""
import sys,json,subprocess
from pathlib import Path
from frozen import np,cv,asm,out
plan=json.loads(Path("core/sections.json").read_text())
# Read each source once. Keep just the outgoing six-frame handle in memory.
def read_chunk(pipe,n):
    a=bytearray()
    while len(a)<n:
        chunk=pipe.read(n-len(a))
        if not chunk:break
        a.extend(chunk)
    return bytes(a)
def section(name):
    a,b=plan[name]
    src=asm/f"final_{name}.mp4"
    stream=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_streams",
                                               "-of","json",str(src)]))["streams"][0]
    assert stream["avg_frame_rate"]=="24/1" and int(stream["nb_frames"])==b-a+1,(name,stream)
    command=["ffmpeg","-loglevel","error","-threads","2","-i",str(src),"-an","-vf",
             "scale=960:540:in_color_matrix=bt709:flags=lanczos","-threads","2",
             "-pix_fmt","bgr24","-f","rawvideo","pipe:1"]
    with subprocess.Popen(command,stdout=subprocess.PIPE) as p:
        for f in range(a,b+1):
            buf=read_chunk(p.stdout,960*540*3)
            yield f,np.frombuffer(buf,np.uint8).reshape(540,960,3)
        assert p.stdout.read(1)==b""
        assert p.wait()==0
def process(k):
    tag=f"R{k:02d}"
    a,b=plan[tag]
    if k in (1,7):last=-1
    else:last=plan[f"R{k-1:02d}"][1]
    next_a=plan[f"R{k+1:02d}"][0] if k in range(7,11) else 865
    marker=out/f"{tag}.complete"
    if marker.exists():marker.unlink()
    for f,x in section(tag):
        if f>=next_a:
            assert cv.imwrite(str(out/f"tail_{k}_{f:04d}.png"),x,[cv.IMWRITE_PNG_COMPRESSION,1])
        elif f<=last:
            tail=cv.imread(str(out/f"tail_{k-1}_{f:04d}.png"))
            assert tail is not None
            u=(f-a+1)/(last-a+2);u=u*u*(3-2*u)
            lin=(1-u)*(tail.astype(np.float32)/255)**2.2+u*(x.astype(np.float32)/255)**2.2
            x=np.rint(255*lin**(1/2.2)).clip(0,255).astype(np.uint8)
        assert cv.imwrite(str(out/f"{f:04d}.png"),x,[cv.IMWRITE_PNG_COMPRESSION,1])
    marker.write_text(str((asm/f"final_{tag}.mp4").stat().st_mtime_ns))
    print(tag,a,b,"final frames read",b-a+1,flush=True)
for k in map(int,sys.argv[1:]):process(k)

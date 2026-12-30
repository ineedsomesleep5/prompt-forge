"""Conform a local ASM proof to exactly 864 frames for the review encode.
Read-only on the picture department. Never estimate missing sections or
optically interpolate motion in an every-other-frame preview.
"""
from pathlib import Path
from fractions import Fraction
import subprocess
from edit import STAGE,ROOT,EV,path

def conform(src,v):
    name=src.relative_to(ROOT).as_posix()
    fps=Fraction(v["avg_frame_rate"])
    n=int(v["nb_frames"])
    if n==path.N and fps==path.FPS and abs(float(v["duration"])-36)<.0001:
        return src,f"The 864-frame picture in {name} was copied without re-encoding."
    if src.parent.resolve()!=(ROOT/"stills/ASM").resolve() or not src.stem.startswith("preview_"):
        raise ValueError("Expected a complete film or a local ASM preview")
    tag=src.stem[len("preview_"):]
    frames=ROOT/"render"/"preview"/tag
    first_black=EV["black"]
    step=1 if (frames/"F_0002.png").exists() else 2
    want=[frames/f"F_{i:04d}.png" for i in range(1,first_black,step)]
    missing=[p.name for p in want if not p.is_file() or p.stat().st_size==0]
    if missing:
        raise ValueError(f"Missing {len(missing)} graded frames, starting with {missing[:8]}")
    assert len(want)*step==first_black-1
    # Input PNGs are counted, never timestamp-rounded by the concat demuxer.
    # The exact shot duration is 846/24. The remaining 18 frames are black.
    t=STAGE/"matched.mp4"
    args=["ffmpeg","-hide_banner","-v","error","-y","-f","image2pipe","-framerate",
          str(path.FPS//step),"-c:v","png","-i","pipe:0","-an",
          "-vf",f"fps={path.FPS},scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv,tpad=stop_mode=add:color=black:stop={path.N-first_black+1},"
          "setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
          "-c:v","libx264","-threads","4","-preset","fast","-crf","14","-tune","film",
          "-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709",
          "-color_trc","bt709","-color_range","tv",
          "-x264-params","colorprim=bt709:transfer=bt709:colormatrix=bt709",str(t)]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
        for file in want: proc.stdin.write(file.read_bytes())
        proc.stdin.close()
        if proc.wait()!=0: raise RuntimeError("Failed to encode the graded frames")
    desc=(f"The ASM reference {name} has {n} frames at {float(fps):g} fps. This review uses the same "
          f"{len(want)} graded PNGs in {frames.relative_to(ROOT).as_posix()}. Each picture is held for "
          f"{step} film frame{'s' if step>1 else ''}, with no interpolation. Frames 847–864 are black.")
    return t,desc

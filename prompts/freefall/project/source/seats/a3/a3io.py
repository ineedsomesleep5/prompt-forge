"""FREEFALL image IO, frame indexing, tools and shared validation."""
import os, sys, re, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE / "lib"), str(ROOT / "common")]
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
            "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"
from freefall_common import low_priority, FPS, FRAMES
low_priority()
import cv2
import numpy as np
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
SETUP = Path(r"C:\Users\rdp\.agents\skills\xblender\setup.txt")
tools = dict(line.split(": ", 1) for line in SETUP.read_text(encoding="utf-8-sig").splitlines() if ": " in line)
BLENDER = Path(tools["Blender"].split(" (")[0])
FFMPEG, FFPROBE = tools["ffmpeg"], tools["ffprobe"]
TURN = ["node", r"C:\demos\_gpu\turn.mjs", "--name", "freefall-a3", "--max-minutes", "15", "--"]
RAW, FINISHED = ROOT / "frames" / "raw", ROOT / "frames" / "finished"
REVIEW = ROOT / "review" / "a3"
MASTER = ROOT / "seats" / "o1" / "master.py"
MIX = ROOT / "audio" / "freefall_mix.wav"

# Picture locks are intentionally interleaved. The second lock includes the dive.
PART_ONE = '1-170,337-440'
PART_TWO = '171-336,441-720'
SEAMS = (170,336,440)
def first_part(n):
    return n<=170 or 337<=n<=440

def local(path):
    path = Path(path).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError(f"Must be in {ROOT}: {path}")
    return path

def frames(spec):
    numbers = set()
    for part in spec.split(","):
        part, _, stride = part.partition("x")
        step = int(stride or 1)
        lo, _, hi = part.partition("-")
        a, b = int(lo), int(hi or lo)
        if not 1 <= a <= b <= FRAMES or step<1:
            raise ValueError(f"Bad frame range {part}")
        numbers.update(range(a, b+1,step))
    return sorted(numbers)

def ranges(nums):
    result = []
    for i in sorted(set(nums)):
        if result and i == result[-1][1]+1:
            result[-1][1] = i
        else:
            result.append([i,i])
    return ",".join(str(a) if a==b else f"{a}-{b}" for a,b in result)

def index(folder):
    entries = {}
    for p in folder.iterdir():
        if p.name.startswith(("_part_", ".")):
            continue
        if p.suffix.lower() not in (".png", ".exr", ".jpg", ".jpeg"):
            continue
        match = re.search(r"(\d+)$", p.stem)
        if match:
            n = int(match.group())
            if n in entries:
                raise ValueError(f"Ambiguous frame {n}: {entries[n]} and {p}")
            entries[n] = p
    return entries

def sha(p):
    with Path(p).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def save_json(path, content):
    import json, threading
    path.parent.mkdir(exist_ok=True,parents=True)
    tmp=path.with_name(f'.{path.stem}_{os.getpid()}_{threading.get_ident()}.tmp')
    tmp.write_text(json.dumps(content,indent=2,allow_nan=False),encoding='utf8')
    tmp.replace(path)

def exr_rgb(path, half=True):
    import OpenEXR
    with OpenEXR.File(str(path),separate_channels=False) as exr:
        if len(exr.parts)!=1:raise ValueError('Expected single-part EXR')
        candidates=[v.pixels for k,v in exr.channels().items() if k in ('RGBA','RGB') or k.endswith('.Combined')]
        if len(candidates)!=1:raise ValueError(f'Missing or ambiguous combined channels {list(exr.channels())}')
        pixels=candidates[0]
        if half and pixels.dtype!=np.float16:raise ValueError(f'Expected half float RGB, got {pixels.dtype}')
        return np.ascontiguousarray(pixels[:,:,:3],dtype='f')

def read(path):
    """Return RGB, integer display code values for PNG, scene-linear float for EXR."""
    if path.suffix.lower() == ".exr":
        return exr_rgb(path)
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if im is None or im.ndim != 3 or im.shape[2] < 3:
        raise ValueError(f"Corrupt or non-RGB frame {path}")
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB)

def validate(im, size, allow8=False):
    if im.shape != (size[1], size[0], 3):
        raise ValueError(f"size {im.shape}, expected {size[0]}x{size[1]} RGB")
    if im.dtype == np.float32:
        if not np.isfinite(im).all():
            raise ValueError("NaN/Inf in EXR")
        floor = 0.0006
    elif im.dtype == np.uint16:
        floor = 655
    elif im.dtype == np.uint8 and allow8:
        floor = 3
    else:
        raise ValueError(f"expected 16-bit PNG or linear EXR, got {im.dtype}")
    if np.count_nonzero(im > floor) < max(8, im.size//30000):
        raise ValueError("black or near-black image")
    return hashlib.sha256(memoryview(np.ascontiguousarray(im))).hexdigest()

def inspect(path, size, allow8=False):
    if path.stat().st_size < 80:
        raise ValueError("empty or truncated")
    im = read(path)
    return validate(im, size, allow8)



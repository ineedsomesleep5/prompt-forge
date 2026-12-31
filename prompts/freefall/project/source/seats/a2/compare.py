"""Side-by-side review of the two approved revisions through the common curve."""
from pathlib import Path
import cv2,sys
from qc import contact
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
for f in sys.argv[1:]:
    shots=[D/'benchmark/NativeB'/('%04d.png'%int(f)),D/'proof/W2'/('%04d.png'%int(f))]
    if not all(x.exists() for x in shots):continue
    ims=[cv2.imread(str(x)) for x in shots]
    contact(ims,['%s   Before   NativeB'%f,'%s   After   Updated glass and lights'%f],ROOT/'review/a2'/('Compare_%s.png'%f),cols=2,w=960,h=540)


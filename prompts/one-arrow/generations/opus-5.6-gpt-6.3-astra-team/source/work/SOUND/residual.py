"""A/B and difference listening with the previous print level-matched."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,"sound")
from edit import np,sf,SPF,RATE,sample,rms,peak,db,filterband,STAGE
out=Path("work/SOUND")
folder=out/"backup_2127"
def stem(name):
    p=f"one_arrow_{name}.wav"
    return sf.read(folder/p)[0],sf.read(STAGE/p)[0]
A,B=stem("mix")
s=slice(sample(1),sample(81))
gain=np.median((B[s]/np.where(abs(A[s])>.002,A[s],np.nan))[abs(A[s])>.002])
print("Level correction",db(gain))
for name,a,b in [("mix",A,B)]+[(key,*stem(key)) for key in ("close","weather","flight","battle","impacts")]:
    diff=b-a*gain
    sf.write(out/f"diff_{name}.wav",diff,RATE,subtype="FLOAT")
    if name=="mix":continue
    regions={"weather":[(511,541),(542,572),(573,591)],
             "flight":[(131,173),(249,290),(414,455),(505,539),(625,668),(675,722)],
             "battle":[(360,378),(391,409)],"impacts":[(641,656),(657,673)],
             "close":[(713,727),(751,768),(818,833),(834,839)]}
    for i,j in regions[name]:
        s=slice(sample(i),sample(j+1))
        print(name,(i,j),"diff vs mix RMS",round(db(rms(diff[s])),1),round(db(rms(B[s])),1),
              "delta peak",round(db(peak(diff[s])),1))
sf.write(out/"test217.wav",B,RATE,subtype="PCM_24")

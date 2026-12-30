"""Evaluate the view-height change against ARMY's actual neck and hat anchors."""
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,"sound")
from passes import cam,path,ground,np,ROOT,json,shift,turn
def near(folder):
    meta=json.loads((folder/"army_meta.json").read_text())
    with np.load(folder/"army_layout.npz") as a: men=a["men"].astype(float)
    ff=np.arange(166,236,.125)
    cc=[cam.at(f) for f in ff]
    lens=np.array([c["loc"] for c in cc])
    r=np.array([c["right"] for c in cc])
    t=np.array([path.tw(f) for f in ff])
    rows=[]
    for i,m in enumerate(men):
        x,y,yaw,s,idx,ph,amp,frq=m[:8]
        if not(4<x<16 and abs(y)<1.65):continue
        data=meta["soldiers"][int(idx)]
        if "neck" not in data or not data["neck"]:continue
        org=np.array([x,y,ground.ground_z(x,y)])
        c,b=np.cos(yaw),np.sin(yaw)
        rot=np.array([[c,-b,0],[b,c,0],[0,0,1]])
        sw=shift(t*frq+ph,1,.010,.014,amp)
        def anchor(p):return org+turn((rot@np.array(p))*s,sw)
        def approach(pos):
            d=np.linalg.norm(pos-lens,axis=1)
            j=d.argmin()
            return [float(ff[j]),round(float(d[j]),3),round(float((pos[j]-lens[j])@r[j]/d[j]),3)]
        neck=approach(anchor(data["neck"]["p"]))
        hat=approach(anchor(data["hat"]))
        if 171<hat[0]<229 and min(hat[1],neck[1])<1.12:
            rows.append([*hat,"neck",*neck,i,data["pose"],data["outfit"]["hat"],data["outfit"]["armour"]])
    return sorted(rows)
if __name__=="__main__":
    folder=ROOT/("work/ARMY/stage" if "--candidate" in sys.argv else "core")
    for row in near(folder):print(row)

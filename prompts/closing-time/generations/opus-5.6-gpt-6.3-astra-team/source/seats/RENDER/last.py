"""Compare raw main, air and graded color in fixed film-end crops."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
fdir=ROOT/'frames'
areas={'CAMERA_cup':(616,852,808,904),'CAMERA_table':(300,696,532,852),'cup':(740,828,970,1044),'rim':(675,625,1014,751),'ring':(1180,777,1535,1018),'wipe':(1450,615,1860,780),'black':(72,25,479,416),'steam':(610,26,942,514)}
rows={};thumbs=[]
for f in (1438,1439,1440):
    if not framefile(fdir/'final',f).is_file():continue
    main=read(framefile(fdir/'raw',f,'exr'));air=read(framefile(fdir/'air',f,'exr'));display=read(framefile(fdir/'final',f))
    thumbs.append(np.vstack((display[760:1070,665:1025],display[755:1020,1165:1525],display[591:777,1460:1820])))
    r={}
    for name,(x0,y0,x1,y1) in areas.items():
        q=np.s_[y0:y1,x0:x1]
        r[name]=[round(float(data[q][...,1].mean()),6) for data in (main,air,display)]
    rows[f]=r
    print(f,'G mean [main, air, PNG]',r)
assert len(rows)==3
for a,b in ((1438,1439),(1439,1440)):
    print('step',b,{k:[round((rows[b][k][0]/max(rows[a][k][0],1e-5)-1)*100,2),round(rows[b][k][2]-rows[a][k][2],3)] for k in areas})
out=local('board/render_tests/last')
jsonfile(out/'end.json',{'boxes':areas,'green':rows})
png(out/'end.png',np.hstack(thumbs))

"""Project cue coordinates into proof frames. A negative result proves an
offscreen point. A positive result cannot prove visibility through occlusion.
Positions are event anchors; broad panels may occupy more than a point.
"""
from check import *
from scipy.spatial.transform import Rotation
from verify import load,sha
def run():
    q=load(SOUND/'qc'/'v4b.json')
    frozen=BASE.parents[1]/q['assembly']
    assert sha(frozen/'camera.json')==q['sources']['camera.json']
    cam=load(frozen/'camera.json')
    E={r['id']:r for r in load(frozen/'events.json')['events']}
    rows=[]
    for k,frames in [('RECEIPT',[313]),('VINYL',[313]),('SPINNER',[313]),('TV_03',[385]),('TURNTABLE',[457]),
        ('FASHION_RIBBON',[457]),('CAB_01',[521]),('CAB_02',[517,521]),('ROCKET_MOTOR',[521,560]),
        ('DRIP_06',[521]),('ESC_CUP',[640]),('ESC_RAIL',[684]),('BOOTH_FLASH_2',[668,700]),
        ('CONTACTOR2',[855]),('FOOD_ARROW',[855]),('FAN',[960,1000,1040]),('MENU_07',[1000]),('MENU_08',[1000]),
        ('CHAIR_CREAK',[1040]),('TABLE_DRIP',[1110]),('DRIP_11',[1110,1150]),('CUP_PAPER',[1235])]:
        e=E[k]
        for f in sorted(set([e['frame'],*frames])):
            pose=cam['frames'][f-1]
            u,v,z=Rotation.from_quat(np.roll(pose['quat'],-1)).inv().apply(np.subtract(e['pos'],pose['pos']))
            d=pose['lens']/cam['sensor']/-z
            x,y=.5+u*d,.5-v*d*16/9
            rows.append(dict(id=k,cue=e['frame'],frame=f,x=round(float(x),3),y=round(float(y),3),
                      distance=round(float(np.linalg.norm([u,v,z])),3),inside=bool(0<=x<1 and 0<=y<1 and z<0)))
    savecsv('review_projection_v4b.csv',rows)
    for r in rows:
        if r['frame']==r['cue']:print(r['id'],r['frame'],r['x'],r['y'],r['inside'])
if __name__=='__main__':run()

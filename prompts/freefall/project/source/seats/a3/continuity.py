"""Audit contact and camera continuity across the take, including the two render locks."""
from a3io import *
import argparse, json
import snapshot
import freefall_common as fc

def measure(root):
    sys.path[:0]=[str(root/'seats/o2')]
    import motion as m
    before=m.state(fc.T_HIT-1.e-7)
    after=m.state(fc.T_HIT+1.e-7)
    T=m.T
    d=np.linalg.norm(before[0]-after[0],axis=-1)
    common=(before[2]>0)&(after[2]>0)
    off=d>.001
    idx=np.flatnonzero(T['name']=='finial')[0]
    cam=json.loads((root/'layout/camera.json').read_text())['frames']
    def height(state):
        return [round(float(state[0][idx,2]),6),round(float(state[2][idx]),6)]
    hero=int(T['hero'])
    hero_end=m.state(fc.phys(685))
    final=m.state(fc.phys(720))
    info=dict(cache=m.cur(),rows=len(d),still_visible=int(common.sum()),jump_over_1mm=int((common&off).sum()),
          jump_over_1cm=int((common&(d>.01)).sum()),worst_mm=round(float(d[common].max())*1000,3),
          kinds={k:int(v) for k,v in zip(*np.unique(T['name'][common&off],return_counts=True))},
          finial=int(idx),finial_half=float(T['half'][idx,2]),finial_heights={i:height(state) for i,state in
                [('before',before),('after',after)]+[(str(f),m.state(fc.phys(f))) for f in (445,446,447,448,449,450,451)]},
          hero_pos_685=hero_end[0][hero].tolist(),hero_scale=float(final[2][hero]),hero_end=final[0][hero].tolist(),
          final_drift_mm=float(np.linalg.norm(hero_end[0][hero]-final[0][hero]))*1000,
          hero_target=json.loads((root/'layout/hero.json').read_text())['rest'])
    with np.load(m.cdir('burst')/'burst.npz') as cache:info['latest_physical_second']=float(cache['t'][-1])
    info['complete_burst']=info['latest_physical_second']>=float(fc.phys(720.25))-1.e-5
    info['rest_error_cm']=round(float(np.linalg.norm(np.array(info['hero_end'])-info['hero_target']))*100,4)
    if info['complete_burst']:
        table=[]
        for n in list(range(640,688))+[699,715,720]:
            row=cam[n-1]
            mat=np.array(row['matrix'])
            p,q,s=m.state(fc.phys(n))
            x,y,z=(p[hero]-mat[:3,3])@mat[:3,:3]
            u=.5-x*row['lens']/z/36
            v=.5+y*row['lens']/z/(36*9/16)
            px=1920*.062*row['lens']/36/-z
            table.append(dict(f=n,u=round(float(u),4),v=round(float(v),4),length_px=round(float(px),1),
                              depth=round(float(-z),4),focus=round(float(row['focus']),4),
                              inside=bool(0<u<1 and 0<v<1 and z<0 and s[hero]>0)))
        info['approach']=table
        info['visible_hero']=ranges(r['f'] for r in table if r['inside'])
    return info
def compare(first,second,frame=440):
    scene=[json.loads((p/'snapshot.json').read_text()) for p in (first,second)]
    a,b=(r['files'] for r in scene)
    changed=[k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)]
    camera=[json.loads((p/'layout/camera.json').read_text())['frames'] for p in (first,second)]
    view=[n+1 for n,(i,j) in enumerate(zip(*camera)) if i!=j]
    fall=[]
    for folder,meta in zip((first,second),scene):
        source=json.loads((folder/'seats/o2/cache/current.json').read_text())['fall']
        fall.append({Path(k).name:v for k,v in meta['files'].items() if 'seats/o2/cache/'+source+'/' in k})
    relevant=sorted(k for k in changed if not k.startswith('seats/o2/cache/'))
    return dict(old=first.name,new=second.name,fall_data_equal=fall[0]==fall[1],
        camera_changed=ranges(view),camera_changed_near_boundary=[n for n in view if abs(n-frame)<10],
        changed_outside_caches=relevant)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--snapshot')
    p.add_argument('--first')
    p.add_argument('--seam',default=440,type=int)
    p.add_argument('--report',type=local,default=HERE/'test'/'motion_check.json')
    a=p.parse_args()
    root=snapshot.tree(a.snapshot) if a.snapshot else ROOT
    data=measure(root)
    if a.first:data['continuity']=compare(snapshot.tree(a.first),root,a.seam)
    print({k:v for k,v in data.items() if k!="approach"})
    save_json(a.report,data)

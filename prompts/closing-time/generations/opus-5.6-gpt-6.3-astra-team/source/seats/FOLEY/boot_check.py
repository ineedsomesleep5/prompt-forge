"""Compare front cabinet switch, deflection, first recognisable title and chip onset.
Uses MACHINES front17 native resolution crops on camera 1.7. They are component
tests. The switch and title are separate cues within a single dry WAV.
"""
from check import *
from verify import sha,load
from unittest.mock import patch
from scipy.spatial.transform import Rotation
from PIL import Image
import machines
sys.path.insert(0,str(BASE.parent/'MIX'))
import mix
def extract():
    orig=machines.chip
    def silent(*a,**k):return np.zeros_like(orig(*a,**k))
    def gen(chip):
        out={}
        class Complete(Exception):pass
        def capture(name,y,*args,**kwargs):
            if name=='arcade_02':raise Complete
            y=band(y,29,None,2)
            out[name]=fade(y,.00022,min(.022,len(y)/SR*.08))
        with patch.object(machines,'out',capture),patch.object(machines,'chip',chip):
            try:machines.arcade()
            except Complete:pass
        return out
    normal=gen(orig)
    muted=gen(silent)
    signals={}
    for name,x in normal.items():
        gain=amp(-3.)/max(abs(x))
        assert np.max(abs(readdry(name)-gain*x))<2.0/8388608.
        signals[name]=gain*(x-muted[name])
    return signals
def run(candidate=None):
    if candidate:assert candidate.isalnum() and candidate.startswith('v6')
    stamp=load(SOUND/'qc'/(candidate+'.json' if candidate else 'last_build.json'))
    manifest=SOUND/(stamp['comparison']['source_manifest'] if candidate else 'foley.json')
    assert sha(SOUND/('mix_'+stamp['version']+'.wav'))==stamp['print_sha256']
    assert all(sha(Path(ct.COMMON)/k)==stamp['sources'][k] for k in ('events.json','camera.json'))
    assert sha(manifest)==stamp['sources']['foley.json']
    cam=ct.load('camera.json')
    old=load(BASE.parents[1]/'master'/'v2'/'camera.json')
    assert cam['sensor']==old['sensor'] and cam['frames'][508:536]==old['frames'][508:536], 'front17 crops no longer match this camera'
    data=load(BASE.parent/'SHOPS'/'placement.json')
    mounts={r['event']:r for r in data['placements'] if r['asset']=='CAB'}
    placement={r['id']:r for r in load(manifest)['events']}
    log={r['id']:r for r in load(SOUND/'qc'/(stamp['version']+'_placement.json')) if r['priority']}
    base=BASE.parent/'MACHINES'/'tests'/'front17'
    signals=extract()
    stage=mix.Stage()
    rows=[];summary=[]
    for name in ('CAB_02','CAB_01'):
        r=placement[name]
        start=r['frame'];fr=start+8
        e=stage.events[name]
        assert r['frame']==e['frame']==log[name]['frame']
        file=Path(r['file']).name
        assert sha(SOUND/r['file'])==stamp['effects']['dry_files'][file]
        x=signals[Path(file).stem]
        assert not np.any(x[:8*mix.SPF])
        _,settings=mix.event_level(stage,r,e)
        settings=mix.stores.perspective(stage,r,e,settings)
        stage.route(name,name,x.astype('f4'),start,e['pos'],**settings)
        j=(fr-1)*mix.SPF
        attack=np.linalg.norm(stage.direct[name][j:j+mix.SPF*2],axis=1)
        voice_ms=round(float(np.flatnonzero(attack>.05*attack.max())[0]*1000/SR),3)
        assert voice_ms<1000/ct.FPS
        q=mounts[name];yaw=np.radians(q['yaw'])
        sy,sz=np.meshgrid(np.linspace(-.202,.202,48),np.linspace(-.147,.147,32))
        sx=.067-.219*sz
        world=np.column_stack([(sx*np.cos(yaw)-sy*np.sin(yaw)).ravel(),(sx*np.sin(yaw)+sy*np.cos(yaw)).ravel(),(1.325+.976*sz).ravel()])+np.array(q['pos'])
        patches=[]
        for f in range(start,fr+5):
            pose=cam['frames'][f-1]
            u,v,z=Rotation.from_quat(np.roll(pose['quat'],-1)).inv().apply(world-np.array(pose['pos'])).T
            with Image.open(base/f'f{f:04}.png') as im:rgb=np.array(im.convert('RGB'),dtype=np.uint8)
            h,w=rgb.shape[:2]
            px=np.rint(w/2+u*pose['lens']*w/(-cam['sensor']*z)).astype(int)
            py=np.rint(h/2-v*pose['lens']*w/(-cam['sensor']*z)).astype(int)
            assert (px>=0).all() and (px<w).all() and (py>=0).all() and (py<h).all()
            p=rgb[py,px].astype('f4');patches.append(p)
        start_ind=len(rows)
        for i,p in enumerate(patches):
            l=p.mean(axis=1)
            rows.append(dict(id=name,frame=start+i,above_135=round(float((l>135).mean()),4),white=round(float((l>244).mean()),4),
               brightest=round(float(l.max()),2),contrast=round(float(l.std()),2),colour=round(float(np.ptp(p,axis=1).mean()),2),
               correlation=round(float(np.corrcoef(p.ravel(),patches[-1].ravel())[0,1]),4)))
        a=rows[start_ind:]
        first=next((s['frame'] for s in a if s['brightest']>160),None)
        full=next((s['frame'] for s in a if s['above_135']>.85),None)
        summary.append(dict(id=name,relay_frame=start,relay_ms=log[name]['onset_ms'],first_light=first,
            first_full_field=full,title_target=fr,chip_direct_ms=voice_ms,title_corr_to_f12=a[8]['correlation']))
    tag='front17_'+stamp['version']
    savecsv(tag+'.csv',rows)
    report=dict(print_sha256=stamp['print_sha256'],source='MACHINES component test / front17',observations=summary)
    (CHECKS/(tag+'.json')).write_text(json.dumps(report,indent=1))
    print(summary)
if __name__=='__main__':run(sys.argv[2] if len(sys.argv)==3 and sys.argv[1]=='--candidate' else None)

"""Prove local camera identity including three-frame handles. The only changed cue
permitted between locked packages is the B directory strike, deactivated by C.
"""
from pathlib import Path
import json,hashlib
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def hashfile(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def conform(src,master,k,cfg):
    owner=load(src/'build.json')
    main=load(master/'build.json')
    for field in ['camera.json','events.json']:
        for folder,doc in ((src,owner),(master,main)):
            assert hashfile(folder/field)==doc['shared'][field],folder/field
    assert owner['shared']['ct.py']==main['shared']['ct.py']
    path=src/'camera.json'
    # EFGH were handed off before the isolated B reframe. They still contain
    # exact 1.7 animation channels and were reopened against camera17.json.
    if (src.name=='v2d' and k in 'EFGH') or (src.name in ('v2e','v2f') and k in 'DEGH'):
        path=src/'camera17.json'
        assert hashfile(path)==hashfile(src.parent/'v2c/camera.json')
    A=load(path);B=load(master/'camera.json')
    lo=max(1,cfg[k]['first']-3);hi=min(cfg[k]['last']+3,1440)
    assert A['frames'][lo-1:hi]==B['frames'][lo-1:hi],('camera',k,lo,hi)
    a,b=[{e['id']:e for e in load(p/'events.json')['events']} for p in (src,master)]
    diff={n for n in a.keys()|b.keys() if a.get(n)!=b.get(n)}
    assert not diff or (diff=={'DIRECTORY'} and k!='B' and b['DIRECTORY']['frame']==158)
    return dict(camera_version=A['version'],camera=hashfile(path),checked_with_handles=[lo,hi],other_part_cues=sorted(diff))

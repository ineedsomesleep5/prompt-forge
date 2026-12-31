"""Regression tests for stop/restart, plate faults, motion checks, tone and lens transforms.
Requires the four small proof frames. All destructive tests use copies in a temporary directory.
"""
from a3io import *
from pathlib import Path
import shutil,tempfile, json
from types import SimpleNamespace
import render_final as driver, picture_qc as qc, finish, snapshot
import OpenEXR

def fails(fn,why):
    try:fn()
    except (ValueError,RuntimeError,OSError) as e:print('PASS',why,'-',str(e)[:120])
    else:raise AssertionError(why)

def verify():
    assert frames('1,2-20x5,701-703')==[1,2,7,12,17,701,702,703]
    assert ranges([7,1,2,3,22,23])=='1-3,7,22-23'
    fails(lambda:frames('0-5'),'reject frame 0')
    fails(lambda:frames('1-721'),'reject beyond 720')
    s=HERE/'test'/'proof'
    size=(384,216)
    with tempfile.TemporaryDirectory(dir=HERE/'test') as tmp:
        root=Path(tmp)/'raw'
        shutil.copytree(s,root)
        q=qc.Tracker(root,size,print,False)
        a=SimpleNamespace(ids=[382,383,384,385],out=root,size=size,key=None,check_only=True)
        assert driver.preflight(a,q)==set()
        print('PASS four real EXRs, both runs resume')
        bad=driver.rawfile(root,384)
        fails(lambda:driver.check_existing(root,382,size,'wrong'),'refuse other snapshot')
        bad.unlink()
        assert driver.preflight(a,q)=={384}
        bad.write_bytes(b'bad')
        assert driver.preflight(a,q)=={384}
        print('PASS stopped and truncated recovery')
        # A status reader on Windows can temporarily deny replacement.
        from unittest.mock import patch
        live=root/'_progress.json'
        real=driver.atomic_json
        attempts=[]
        def reader_in_use(path, content):
            attempts.append(path)
            if len(attempts)<3:raise PermissionError('occupied')
            real(path, content)
        with patch.object(driver, 'atomic_json', reader_in_use):
            driver.save_json(live, dict(last=384))
        assert len(attempts)==3 and driver.load_json(live)['last']==384
        with patch.object(driver,'atomic_json', side_effect=PermissionError('occupied')),patch.object(driver.time,'sleep'):
            driver.save_json(live, dict(last=385))
            assert driver.load_json(live)['last']==384
            try:driver.save_json(root/'critical.json', dict(last=385))
            except PermissionError:pass
            else:raise AssertionError('Mandatory provenance write did not fail')
        print('PASS retry locked progress and preserve mandatory provenance')
        good=driver.rawfile(root,383)
        shutil.copyfile(good,bad)
        assert driver.preflight(a,q)=={384}
        print('PASS detect modified source bytes')
        fails(lambda:q.add(1,*qc.measure(good,size)),'repeated RGB')
        x=read(good)
        def check_image(a):
            OpenEXR.File({},dict(RGB=np.ascontiguousarray(a.astype(np.float16)))).write(str(bad))
            return qc.measure(bad,size)
        fails(lambda:check_image(np.zeros_like(x)),'black frame')
        y=x.copy()
        y[100:155,30:130]=0.
        fails(lambda:check_image(y),'black area')
        y=x.copy()
        y[18,18,1]=float('nan')
        fails(lambda:check_image(y),'nonfinite')
        fails(lambda:check_image(x[2:]),'wrong dimensions')
        t=qc.Tracker(root,size,print,False)
        for i,z in enumerate([x,np.roll(x,3,axis=1),x+1.6,np.roll(x,9,axis=1)],1):
            t.add(i,*check_image(z))
        assert 'single_frame_jump' in t.alerts[3] and 2 not in t.alerts
        print('PASS isolated luminance change and steady camera pan',t.alerts)
        assert np.array_equal(finish.grade(x,1),finish.grade(x,1))
        assert not np.array_equal(finish.grade(x,1),finish.grade(x,2))
        assert np.array_equal(finish.grade(x,1,grain=0),finish.grade(x,2,grain=0))
        print('PASS deterministic grain, one exposure')
        cmd=driver.command(SimpleNamespace(tree=ROOT,chunk=40,minutes=13,res='1920x1080',
                    samples=24,out=root,noise=.04,test=False),[1,2,3])
        assert cmd[:len(TURN)]==TURN
        assert int(cmd[cmd.index('--chunk')+1])<=40
        assert frames(cmd[cmd.index('--frames')+1])==[1,2,3]
        f,row=driver.parse_profile('[master] --final from frame 16: samples, noise, min, bounces = (40, 0.035, 18, 9)')
        assert f==16 and row==[40,.035,18,9]
        profile=driver.profile_table(ROOT)
        assert driver.profile_at(ROOT,16,{16:profile[16]})==profile[16]
        row=profile[16].copy()
        row[1]=float(np.float32(row[1]))
        assert driver.profile_at(ROOT,16,{16:row})==row
        row[1]=float(np.nextafter(np.float32(row[1]),np.float32(1)))
        fails(lambda:driver.profile_at(ROOT,16,{16:row}),'changed threshold by one ULP')
        fails(lambda:driver.profile_at(ROOT,16,{16:[1,.1,1,1]}),'wrong production preset')
    print('All tests passed.')
if __name__=='__main__':verify()
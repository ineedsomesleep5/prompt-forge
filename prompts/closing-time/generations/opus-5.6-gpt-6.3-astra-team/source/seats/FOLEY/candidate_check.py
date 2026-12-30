"""Exercise upcoming cue changes in memory, leaving the current print and source WAVs intact."""
from check import *
import fixtures, machines, moving, details, power, place, close_detail
from unittest.mock import patch
def run():
    result={}
    master=fixtures.lamp_report()
    lamps=json.loads(master.read_bytes())
    e=ct.events(id='FOOD_ARROW')[0]
    sign=next(l for l in lamps if l['fate']=='early' and l['ev']==e['bank'] and l['kind']=='sign')
    if min(sign['hits'])!=e['frame']:
        try:fixtures.lamps_for(e,[sign])
        except RuntimeError:print('Stale sign bake rejected',master)
        else:raise AssertionError('Stale sign was accepted')
    c=power.curve(sign['kind'],sign['ev'],sign['name'],fate=sign['fate'])
    prospective=dict(sign,on=c.on,off=c.off,hits=c.hits)
    src,matching=fixtures.lamps_for(e,[prospective])
    attempts=matching[0]['hits']
    print('Live LIGHT law, before master bake:',attempts)
    def inspect(name,signal,*a,**kw):
        if name not in ('fan','rocket_motor','rocket_dust','lamp_food_arrow','crushed_cup','arcade_00','arcade_01','esc_slip','oak_settle','table_drop') and not name.startswith('vent_bed'):return
        loop=kw.get('loop',0)
        y=band(signal,29,None,2)
        y=seamless(y,loop) if loop else fade(y,.00022,.022)
        pk=np.max(np.abs(y))
        y*=amp(-3)/pk
        i=np.flatnonzero(np.abs(y)>amp(-3)*.05)[0]
        assert np.isfinite(y).all() and pk>1.e-6
        result[name]=dict(ms=round(float(i*1.e3/SR),4),rms_db=round(float(db(rms(y))),2),samples=len(y))
        assert i<SR/ct.FPS
        if loop:
            result[name]['wrap']=round(float(abs(y[0]-y[-1])/rms(np.diff(y))),3)
            assert result[name]['wrap']<5
        if name=='lamp_food_arrow':
            result[name]['pulse_ms']=[]
            for fr in attempts:
                p=(fr-e['frame'])*SR//ct.FPS
                head=abs(y[p:p+round(.012*SR)])
                assert np.max(head)>amp(-50)
                dt=float(np.flatnonzero(head>.2*np.max(head))[0]*1.e3/SR)
                result[name]['pulse_ms'].append(round(dt,4))
    with patch.object(details,'out',inspect),patch.object(machines,'out',inspect):
        details.fan(); machines.rocker(); details.rustle();machines.arcade();machines.escalator()
    with patch.object(close_detail,'out',inspect),patch.object(details,'out',inspect):
        close_detail.settle();details.vents()
    # Fixtures takes come from the current law here. The production refresh
    # requires the actual next lamp bake with identical onset, never this test.
    import tempfile
    with tempfile.TemporaryDirectory(dir=CHECKS) as d:
        tmp=Path(d)
        (tmp/'checks').mkdir()
        report=tmp/'lamps.json'
        report.write_text(json.dumps([prospective]))
        with patch.object(fixtures,'BASE',tmp),patch.object(fixtures,'lamp_report',lambda:report),patch.object(fixtures,'out',inspect),patch.object(ct,'events',lambda:[e]):
            fixtures.fixtures()
        prev=json.loads((CHECKS/'lamp_hits.json').read_text())
        prev.update(json.loads((tmp/'checks'/'lamp_hits.json').read_text()))
        inventory={p.name for p in LIB.glob('*.wav')}
        inventory.update({'lamp_food_arrow.wav','oak_settle.wav','table_drop.wav'})
        events=ct.events()
        index=place.index(events,prev,inventory)
        coverage={r['id'] for r in index}
        assert coverage=={e['id'] for e in events if e['type']!='music'}
        print('Candidate placements',len(index),'from',len(coverage),'of',len(events))
        print([(r['id'],r['frame'],r['file']) for r in index if r['id'] in ('CAB_01','CAB_02','ESC_CUP','FOOD_ARROW')])
    assert len(result)==15
    import kinematics
    e=ct.events(id='ESC_SLIP')[0]
    t=t_((e['end']-e['frame'])/ct.FPS)
    drag,first,bottom=kinematics.slip_profile(t)
    ramp=np.flatnonzero(drag>=.5)
    print('Slip f',e['frame'],'resolved rollback +',round(first*1000,2),'ms, half scrape +',round(t[ramp[0]]*1000,2),'ms, trough +',round(bottom*1000,2),'ms')
    assert abs(t[ramp[0]]-first)<1./ct.FPS
    # Reordering physical cabinets must not exchange their instruments.
    cabinets=[e for e in ct.events() if e['type']=='cabinet']
    mapping={r['id']:r['file'] for r in place.index(cabinets)}
    assert mapping=={r['id']:r['file'] for r in place.index(list(reversed(cabinets)))}
    e=ct.events(id='ROCKET_MOTOR')[0]
    high,low=moving.extremes((e['end']-e['frame'])/ct.FPS,ct.FPS)
    print('First rocker high/low',*[e['frame']+round(t[0]*ct.FPS) for t in (high,low)])
    print(result)
    (CHECKS/'candidate_measurement.json').write_text(json.dumps(result,indent=1))
if __name__=='__main__':run()

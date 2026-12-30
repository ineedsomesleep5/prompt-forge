"""Fast incremental handoff. Call before a mix build, not while printing.
Regenerate only light layers for current master and any retimed moving machinery.
"""
import sys,json,hashlib
import booth, fixtures, place, details, machines, store_detail, electrical, close_detail, moving
from refs import BASE, SOUND, ledger
from electrical import ct
from pathlib import Path
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
def state():
    events=ct.events()
    def durations(ids):return {e['id']:e['end']-e['frame'] for e in events if e['id'] in ids}
    mach=BASE.parent/'MACHINES'
    return {
        'fixtures':[digest(fixtures.lamp_report()),fixtures.lamp_report().relative_to(BASE.parents[1]).as_posix(),digest(Path(ct.COMMON)/'power.py'),digest(BASE/'fixtures.py'),[(e['id'],e['frame'],e['end']) for e in events if e['type'] in ('tube','sign','neon','arrow')]],
        'booth':[(e['id'],e['frame'],e['end']) for e in events if e['id'].startswith('BOOTH_')],
        'escalator':[durations(['ESC_START','ESC_JAM','ESC_SLIP','ESC_RUN','ESC_RAIL','ESC_HEAD']),digest(mach/'drive_chain.py'),digest(BASE/'kinematics.py'),ct.ESC_SPEED],
        'servo':[durations(['SECURITY','TURNTABLE','SPINNER','FAN']),digest(mach/'pivots.py')],
        'rustle':[durations(['RECEIPT','ESC_CUP','CUP_PAPER','PALM_RUSTLE','ROCKET_DUST','ESC_LEAVES','GRIT']),digest(moving.dust_source()),digest(BASE/'details.py')],
        'fan':[durations(['FAN']),digest(BASE/'moving.py')],
        'rocker':[durations(['ROCKET_MOTOR']),digest(BASE/'moving.py')],
        'arcade':[durations(['ROCKET','ROCKET_MOTOR']),digest(BASE/'machines.py')],
        'store_detail':[durations(['VINYL','FASHION_RIBBON']),digest(BASE/'store_detail.py')],
        'vents':[durations(['VENT_%02d'%n for n in range(1,6)]),digest(BASE/'details.py')],
        'settle':[digest(BASE/'close_detail.py')],
        'last_tick':[len([e for e in events if e['type']=='tick']),digest(BASE/'electrical.py')],
        'placement':[digest(Path(ct.COMMON)/'events.json'),digest(BASE/'place.py')],
    }
def main():
    path=BASE/'checks'/'refresh_state.json'
    prior=json.loads(path.read_text()) if path.is_file() else {}
    current=json.loads(json.dumps(state()))
    order=[fixtures.fixtures,booth.booth,machines.escalator,details.servo,details.rustle,machines.arcade,store_detail.store_detail,details.fan,machines.rocker,electrical.last_tick,details.vents,close_detail.settle]
    # The fallback report is a live workspace for other seats. Once we have
    # printed fixture takes, ignore isolated test changes until the first master.
    fallback=fixtures.lamp_report().parent.name=='common'
    if fallback and prior.get('fixtures') and (BASE/'checks'/'lamp_hits.json').is_file():
        current['fixtures'][0]=prior['fixtures'][0]
    dirty=[fn for fn in order if prior.get(fn.__name__)!=current[fn.__name__]]
    print('Changed:',[fn.__name__ for fn in dirty],'placement',prior.get('placement')!=current['placement'])
    if '--preview' in sys.argv:return
    for fn in dirty:fn()
    if dirty or current['placement']!=prior.get('placement'):
        place.main()
        ledger()
    after=json.loads(json.dumps(state()))
    if fallback and fixtures.lamp_report().parent.name=='common' and fixtures.fixtures not in dirty:
        after['fixtures'][0]=current['fixtures'][0]
    if current!=after:raise RuntimeError('Inputs changed during refresh. Repeat before mixing.')
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(current,indent=1),encoding='utf8')
    temp.replace(path)
if __name__=='__main__':main()

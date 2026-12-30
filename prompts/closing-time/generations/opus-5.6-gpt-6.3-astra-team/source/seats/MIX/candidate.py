"""Build the director's private v6 audition on the CPU. Never publish here.

The production v5 stem faders, linked limiter gain, timeline, listener, room
and all non-targeted voices remain frozen. A signed-off change would use the
separate promotion operation. New audio for comparison is always registered.
"""
from check import *
import contextlib,hashlib
from datetime import datetime
import shutil

V5='a32160be2f587b4c36572ef688f84e75d03f52e33228d8c2fcd16246957b840b'
GAIN=QC/'v5_linked_gain.npy'
BASE=QC/'v5_frozen.json'
FIVE=readjson(QC/'v5.json')
PROG=readjson(QC/'program.json')
MASTER=SOUND/'final_mix.wav'
RAW=SOUND/'foley.json'
ALT=SOUND/'foley_v6.json'
TESTDIR=SOUND/'candidates'
def stamp():
    assert sha(MASTER)==sha(SOUND/'mix_v5.wav')==V5==FIVE['print_sha256']
    assert readjson(QC/'last_build.json')['version']=='v5'
    assert inputs()==FIVE['sources']
    assert fingerprint()==FIVE['program_input']==PROG['input']
    assert sha(QC/'geometry.json')==FIVE['geometry_hash']
    assert sha(ROOT/FIVE['assembly']/'lamps.json')==FIVE['master_lamp_report']
    return dict(stems={k:sha(STEMS/(k+'.wav')) for k in FIVE['stems']},
        active=sha(QC/'last_build.json'),placement=sha(QC/'placement.json'),
        mix=sha(MASTER),manifest=sha(RAW),tape=sha(PROGRAM/'pa_room.wav'),
        room=sha(PROGRAM/'atmosphere_room.wav'))

def render(foley,trim,tone=None):
    s=Stage();s.candidate=True
    sources=effects(s,polish=True,manifest=foley,relay_trim=trim,fixture_tone=tone or {})
    assert not sources['missing_events'] and not sources['manifest_changes']
    assert all(sha(SOUND/'dry'/file)==h for file,h in sources['dry_files'].items())
    channels=balance(s,premaster(s))
    s.log+=PROG['placements']
    return s,sources,channels

def freeze():
    before=stamp()
    s,src,d=render(RAW,{})
    assert src==FIVE['effects']
    out,gain,stats=finish(s,sum(d.values()))
    print('Check v5 reconstruction',stats)
    errors={}
    for name in d:
        old=snd(STEMS/(name+'.wav'))
        diff=old-d[name]*gain[:,None]
        errors[name]=float(np.abs(diff).max())
    print('v5 stem maxima',errors)
    assert max(errors.values())<=2.e-6
    print('v5 residual before dither',float(db(rms(out-snd(MASTER)))))
    assert rms(out-snd(MASTER))<1.e-7
    assert stamp()==before
    np.save(GAIN,gain)
    writejson(BASE,dict(sources=before,max_error=errors,gain_sha=sha(GAIN)))
    print('v5 reference locked for comparisons')

def approvals(s,fronds=False):
    # Include the first contacts of each group and return to the same tail.
    # All actual event positions remain in common.
    at=lambda name:(s.events[name]['frame']-1)*SPF
    return {
        'tape':(at('MUSIC_START'),at('PALM_RUSTLE'),.045,.43),
        'arcade':(at('ARCADE_SIGN_01'),at('TICK_23')+10*SPF,.005,2/ct.FPS),
        'menus':(at('FROND_01' if fronds else 'MENU_01'),at('TABLE_DRIP')-7*SPF,.005,.6)}
def window_gain(span):
    i,j,left,right=span
    t=np.arange(j-i)/FS
    return (ramp(t,0,left)*ramp(t,t[-1],t[-1]-right)).astype(F)
def tape_trim(amount=4.):
    # These are the physical switches, not the fountains' water or a PA boost.
    return {'FOUNTAIN_01':-.83*amount,'FOUNTAIN_02':-amount,'FOUNTAIN_03':-amount,'HVAC':-amount}

def voicing(name,depth,space=0):
    # Restore the weight of the housings and their reflected tails, keeping
    # the newly quieter, less regular contacts. No change to any other sound.
    if name.startswith('ARCADE_'):profile=(3.51,3.6,3.37)
    elif name.startswith('FROND_'):profile=(3.32,3.38,3.35)
    elif name=='ROCKET':profile=(1.8,1.25,2.7)
    else:profile=(1.91,1.82,2.29)
    a,b,c=profile
    # Redistribute a little of the switch from point source to room.
    scale=1. if name.startswith(('ARCADE_','FROND_')) else .68
    return [round(k,4) for k in (a*depth-1.68*space*scale,b*depth,c*depth+5.97*space*scale)]

def candidate(tag,manifest,trim,only_tape=False,save_stems=False,body=0.,space=0.):
    if not tag.startswith('v6') or not tag.isalnum():raise ValueError(tag)
    checked=readjson(BASE)
    if checked['sources']!=stamp() or sha(GAIN)!=checked['gain_sha']:raise RuntimeError('v5 reference changed')
    gain=np.load(GAIN)
    active=readjson(RAW)['events'];trial=readjson(manifest)['events']
    assert len(active)==len(trial)
    changes=[]
    for old,new in zip(active,trial):
        if old!=new:
            assert dict(new,file=old['file'])==old
            assert Path(new['file']).parent.as_posix()=='dry'
            changes.append(dict(id=old['id'],file=old['file'],new=new['file']))
    if not only_tape:assert changes
    print('Sources replaced',changes,flush=True)
    pin=sha(manifest)
    tone={x['id']:voicing(x['id'],body,space) for x in changes} if body else {}
    s,src,d=render(manifest,trim,tone)
    scopes=approvals(s,any(x['id'].startswith('FROND_') for x in changes))
    if only_tape:scopes={'tape':scopes['tape']}
    relevant={a['new'] for a in changes}
    changed={r['stem'] for r in s.log if r['reference'] in relevant}
    assert not changed.intersection({'power','clock','cup','music','escalator'})
    print('New voices placed in',changed)
    active_mask=np.zeros(N,bool)
    shapes={}
    for name,(i,j,left,right) in scopes.items():
        active_mask[i:j]=True
        shapes[name]=window_gain(scopes[name])
    out=sum(d.values())*0
    events=[]
    folder=TESTDIR/tag
    frozen={}
    if save_stems:folder.mkdir(exist_ok=True,parents=True)
    for name in FIVE['stems']:
        source=STEMS/(name+'.wav')
        old=snd(source)
        for region,span in scopes.items():
            targets=({'fixtures','detail','reverb'} if region=='tape' else changed|{'reverb'})
            if name not in targets:continue
            i,j=span[:2]
            new=d[name][i:j]*gain[i:j,None]
            w=shapes[region][:,None]
            old[i:j]+=w*(new-old[i:j])
        out+=old
        if save_stems:
            dest=folder/(name+'.wav')
            wav(dest,old,'FLOAT')
            frozen[name]=sha(dest)
            events.append((dest,'candidate.py','Private '+tag+' post-master comparison stem'))
    # Keep actual v5 fixed-point samples outside the marked edits. Within
    # each edit use exactly the v5 random sequence for 24-bit TPDF dither.
    rng=np.random.default_rng(1996)
    raw=np.round(out.astype(float)*2**23+rng.random(out.shape)-rng.random(out.shape))/2**23
    prior=snd(MASTER)
    raw[~active_mask]=prior[~active_mask]
    assert np.max(np.abs(raw))<1.
    result=raw.astype(F)
    assert np.array_equal(result[~active_mask],prior[~active_mask])
    assert stamp()==checked['sources'] and sha(manifest)==pin
    y=profile(result)
    print('v6 measurement',y)
    print('Stem residual dBFS',db(rms(result-out)))
    print('Zero-difference outside edits',np.count_nonzero((result!=prior)[~active_mask]))
    report={k:v for k,v in FIVE.items() if k not in ('seconds_elapsed','output','effects','print_sha256')}
    output=SOUND/('mix_'+tag+'.wav')
    wav(output,result)
    events.append((output,'candidate.py','Private director comparison '+tag+', based on locked v5'))
    ledger(events)
    report.update(version=tag,print_sha256=sha(output),date=datetime.now().isoformat(timespec='seconds'),
        sources={**inputs(),'foley.json':pin},effects=src,published=False,output=y,relay_trim=trim,fixture_tone=tone,fixture_body=body,fixture_space=space,
        parent_print_sha=V5,stem_sha=frozen,stem_directory=folder.relative_to(SOUND).as_posix(),
        comparison=dict(windows=scopes,changed_dry=changes,frozen_linked_gain=checked['gain_sha'],
            samples_unchanged_outside=True,source_manifest=manifest.name,private=True))
    writejson(QC/(tag+'.json'),report)
    writejson(QC/(tag+'_placement.json'),s.log)
    if save_stems:checks(tag,folder,manifest)
    assert stamp()==checked['sources']
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['freeze','pilot','try','full'])
    p.add_argument('--tag',default='v6')
    p.add_argument('--depth',type=float,default=4.)
    p.add_argument('--body',type=float,default=0.)
    p.add_argument('--space',type=float,default=0.)
    p.add_argument('--foley',choices=['foley_v6.json','foley_v6b.json','foley_v6p.json','foley_v6fronds.json','foley_v6f.json'],default=ALT.name)
    args=p.parse_args()
    if args.mode=='freeze':freeze()
    elif args.mode=='pilot':candidate('v6tape',RAW,tape_trim(args.depth),True)
    else:candidate(args.tag,SOUND/args.foley,tape_trim(args.depth),False,args.mode=='full',args.body,args.space)

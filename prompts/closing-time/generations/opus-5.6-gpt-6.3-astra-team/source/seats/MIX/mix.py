"""Rebuild premix, room return, stems and delivery. Run from project root."""
from program import prepare, fingerprint
from space import *
from meter import *
import perspective, passby, stores, focus
import sys, argparse, hashlib
from datetime import datetime

QC=SOUND/'qc'
STEMS=SOUND/'stems'
PROGRAM=SOUND/'music'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def inputs():
    paths=[COMMON/'events.json',COMMON/'camera.json',COMMON/'ct.py',SOUND/'foley.json']
    return {p.name:sha(p) for p in paths if p.exists()}
def event_level(s,r,e):
    name=r['id']; role=r['role']; level=float(r['gain_db'])
    priority=role!='bed'; room=1.; air=0.; width=1.65
    b=s.cue
    a,h=b['hero']
    start,stop=b['shutdown']
    table=b['table'][0]
    wide=ride([(a-2,0),(a-.5,1),(h-.35,1),(h+.75,0)])
    retreat=ride([(h,0),(h+2,.16),(table,1),(start,1.3)])
    typ=e['type']
    if name in ('STEAM','PENDANT','CUP_PAPER') or typ=='ring':
        stem='cup'
        room=.25
        if name=='PENDANT':
            level+=-5.+ride([(table,-7),(start-4.5,-5.),(start-3.3,1.45),(start-.41,1.92),(stop,.1)])
        elif name=='STEAM':
            level+=ride([(table-3,-20),(table+1.,-3),(start,2.9),(stop,-1.3)])
        elif typ=='ring':level+=4.0
        else:level+=5.
    elif typ in ('vinyl','ribbon'):
        stem='detail'
    elif name in ('CHAIR_CREAK','TABLE_DRIP') or typ in ('chair','creak'):
        stem='detail'
        room=.48 if typ!='drip' else .36
        width=1.39
        level-=2.75 if typ!='drip' else 4.25
    elif role=='bed':
        stem='plant'; room=.46
        level+=-3.2-3.5*wide-4.9*retreat
        if name=='MENU_05' and 'bad_choke' in r['file']:
            # The menu is on the right until the operator swings past the tables.
            first=ct.t(s.events.get('CHAIR_CREAK',s.events['FAN'])['frame'])
            room=.24
            level+=ride([(first-1.58,0),(first-.72,13.5),(first-.28,14.5),(first+.12,6.8),
                         (first+.58,13.6),(first+1.14,8.6),(first+2.,0)])
    elif typ in ('tick','shiver','snap') or name=='DUST_SLIDE':
        stem='clock'
        if name in ('TICK_57','TICK_58','TICK_59'):
            level+=14.75;room=.72;air=.39
            if name=='TICK_59':room=.32
        elif name in ('TICK_02','TICK_03','TICK_04'):
            level-=8.9 if name!='TICK_04' else 14.25
            room=.87
        elif typ=='tick':level-=4.
        elif name=='THREAD_SNAP':level+=4.
        elif name=='DUST_SLIDE':level+=3.
    elif typ in ('contactor','bank','bank_off'):
        stem='power'
        if name=='CONTACTOR': level-=7.4;room=.62
        elif name=='CONTACTOR2':level-=5.65;room=.90
        elif name=='ESC':level-=6.77;room=1.025;air=.023
        elif name in ('B1','B2','B3','B4','B5','COURT','WEST'):
            level+=dict(B5=.21,B4=1.76,B3=4.68,B2=7.05,B1=6.67,COURT=3.06,WEST=-1.62)[name]
            room=dict(B5=.702,B4=.68,B3=.57,B2=.467,B1=.37,COURT=.25,WEST=1.22)[name]
            air=dict(B5=.026,B4=.053,B3=.082,B2=.12,B1=.16,COURT=.2,WEST=0.)[name]
        elif typ=='bank_off':
            stem='drop'
            level+=-4.25
            rank=sorted({v['frame'] for v in s.events.values() if v['type']=='bank_off'}).index(e['frame'])
            room=.47*(.884**rank)
            air=.016*rank
            if name in ('OFF_F1','OFF_F2','OFF_F3'):level-=2.4
        else:level-=4.1
    elif name in ('ESC_START','ESC_JAM','ESC_LEAVES','ESC_SLIP','ESC_RAIL','ESC_CUP','ESC_RUN','ESC_HEAD'):
        stem='escalator'
        level+=dict(ESC_START=-3.6,ESC_JAM=-6.5,ESC_LEAVES=-1.2,ESC_SLIP=-5.7,
                    ESC_RAIL=-3.1,ESC_CUP=4.3,ESC_RUN=-1.78,ESC_HEAD=-1.65)[name]
        room=.82
        if name in ('ESC_HEAD','ESC_RUN'):
            level+=ride([(a-2,0.),(a-.1,-4.8),(h,-5.4),(h+2,-7),(table,-12),(start,-17)])
    elif typ in ('crt','cabinet','claw','motor','fan','servo') or role=='ride':
        stem='machines'
        level+=dict(crt=-1.55,cabinet=-1.3,fan=.3,servo=2.2,claw=-.3).get(typ,-1.)
        if name in ('TURNTABLE','SPINNER','ROCKET_MOTOR'):
            level+=ride([(ct.t(e['frame'])+.78,0),(ct.t(e['frame'])+4,-3.4),
                (a-4,-6.2),(a-1,-12),(table,-18)])
        if typ=='fan':level-=3.8*retreat
        room=.83
    elif typ in ('drip','grit','rustle','paper','dust','vent') or name=='HVAC':
        stem='detail'
        if name=='DRIP_01':
            room=1.45;level-=6.3
        elif name in ('DRIP_12','DRIP_10'):level-=2.
        elif typ=='drip':level+=2.5
        elif name=='RECEIPT':level+=4.1
    else:
        stem='fixtures'
        level+=dict(tube=2.,neon=.25,halogen=2.55,bulb=1.4,led=4.4).get(typ,0.)
        if name.startswith('MENU_'):level+=2.6
        if name=='BOOTH_STRIP':level+=1.33
        if typ=='arrow':room=.52;level+=1.15;air=.105
        room=.74
    return stem,dict(level=level,room=room,priority=priority,air=air,radius=width,reference=r['file'])

def effects(s,polish=None,manifest=None,relay_trim=None,fixture_tone=None):
    if polish is None:
        meta=QC/'last_build.json'
        polish=meta.exists() and readjson(meta).get('foreground_pass',False)
    f=readjson(manifest if manifest is not None else SOUND/'foley.json')
    if relay_trim is None:
        latest=QC/'last_build.json'
        relay_trim=readjson(latest).get('relay_trim',{}) if latest.exists() else {}
    if fixture_tone is None:
        latest=QC/'last_build.json'
        fixture_tone=readjson(latest).get('fixture_tone',{}) if latest.exists() else {}
    if f['sr']!=FS:raise ValueError(f['sr'])
    mismatches=[]; source_hash={}
    for r in f['events']:
        name=r['id']
        if name not in s.events:
            mismatches.append((name,'removed'));continue
        e=s.events[name]
        if (int(r['frame'])!=int(e['frame']) or np.linalg.norm(np.subtract(r['pos'],e['pos']))>.003):
            mismatches.append((name,'using event position/time'))
        p=SOUND/r['file']
        if p.name not in source_hash:source_hash[p.name]=sha(p)
        x=snd(p)
        if x.ndim!=1:raise ValueError(p)
        bus,settings=event_level(s,r,e)
        settings=stores.perspective(s,r,e,settings)
        if polish:x,settings=focus.foreground(s,r,x,settings)
        if name in relay_trim and r['role']!='bed':
            settings['level']+=relay_trim[name]
        if name in fixture_tone and r['role']!='bed':
            assert bus=='fixtures'
            lift,body,return_db=fixture_tone[name]
            settings['level']+=lift
            settings['room']*=float(amp(return_db))
            x=bell(x,880,.86,body)
        end=r.get('end_frame')
        if end is not None:
            stop=int(e['end']) if r['loop'] else int(end)
            n=(stop-int(e['frame']))*SPF
            if n<=0:raise ValueError(name)
            if r['loop']:
                x=fade(np.resize(x,n),.060,.085)
            else:
                x=fade(x[:n],0,.036)
        if name=='ESC': x=bell(x,153,.78,4.35)
        if r['role']=='bank':
            # Starter attack moves into focus as the row reaches the camera.
            extra=dict(ESC=-4.4,B5=1.45,B4=1.61,B3=1.76,B2=2.,B1=2.7,COURT=7.74,WEST=-3.4)
            if name in extra:x=bell(x,2750,.59,extra[name])
        s.route(name,bus,x,e['frame'],e['pos'],lane='drop' if bus=='drop' else 'default',**settings)
        if bus=='drop':s.log[-1]['stem']='power'
    missing=sorted(set(s.events)-{r['id'] for r in f['events']}-{'MUSIC_START','MUSIC_SAG','MUSIC_STOP'})
    print('Effects',len(f['events']),'sources',len(source_hash),'unmapped',missing,'mismatches',len(mismatches),flush=True)
    return dict(missing_events=missing,manifest_changes=mismatches,dry_files=source_hash,
                layers=len(f['events']),source_version=f['source_version'])
def audit(name,y):
    d=db(rms(y));p=db(np.max(np.abs(y)))
    print('%-14s %6.2f peak   %6.2f RMS'%(name,p,d))
def premaster(s):
    direct=s.direct
    direct['reverb']=s.convolve()
    direct['atmosphere']=snd(PROGRAM/'atmosphere_room.wav')
    direct['music']=perspective.bloom(snd(PROGRAM/'pa_room.wav'),s)
    direct['drop_return']=filt(s.convolve('drop'),66,'highpass')
    for lane in ('plant','reverb','atmosphere','drop_return'):
        direct[lane]=perspective.shade(direct[lane])
    # A few mains resonances build disproportionately as the feeds sum.
    for name in ('fixtures','escalator','machines','reverb'):
        y=direct[name]
        y=bell(y,120,12,-4.0 if name!='escalator' else -3.1)
        if name in ('fixtures','reverb'): y=bell(y,360,15,-2.55)
        direct[name]=y
    # Remove subsonic motion and control harmonics in the continuous beds.
    direct['plant']=bell(bell(direct['plant'],120,8,-3.),240,8,-1.)
    direct['reverb']=bell(filt(direct['reverb'],65,'highpass'),165,.72,-2.25)
    passby.travel(direct,s)
    perspective.clear_beds(direct,s)
    stores.openings(s,direct)
    # Carve room around the mechanical clock answers. Avoid ducking the clock
    # itself or the directional click of the hand.
    t1,t2=(ct.t(s.events[k]['frame']) for k in ('TICK_02','TICK_03'))
    pocket=ride([(t1-.34,0),(t1-.043,-3.4),(t1+.12,-3.4),(t1+.44,0),
                (t2-.18,0),(t2,-.65),(t2+.32,0)])
    direct['reverb']*=ampframes(amp(pocket))[:,None]
    a,b=s.cue['hero']
    level=ride([(a-1.02,-.43),(a+.39,-3.9),(a+1.21,-2.8),(b-.3,-2.52),(b+1.4,-.3)])
    direct['music']*=ampframes(amp(level))[:,None]
    bus={'reverb':-3.75,'plant':-.5,'music':-1.56,'atmosphere':-2.5,'cup':.52}
    # Leave space for the relay click, then push up the lower, sustained
    # cabinet resonances. This keeps the last pair big with a finite peak budget.
    bank_curve=[(0,0)]
    for label,push in [('B2',.41),('B1',1.31),('COURT',2.62)]:
        start_frame=s.events[label]['frame']
        at=ct.t(start_frame)
        bank_curve.extend([(at,0),(at+.055,.10*push),(at+.159,push),(at+.381,push),(at+.496,0)])
    direct['power']*=ampframes(amp(ride(bank_curve)))[:,None]
    # Let the close ceiling glass and mercury starters carry more of the transient.
    at=ct.t(s.events['COURT']['frame'])
    direct['fixtures']*=ampframes(amp(ride([(at-.05,0),(at+.115,3.11),(at+.36,3.72),(at+.53,0)])))[:,None]
    # Smooth only the nearer breaker transient peaks. Keep the first relay out
    # of the main limiter, preserving the small starter tinks underneath it.
    i0=(s.events['B1']['frame']-1)*SPF
    i1=(s.events['WEST']['frame']-1)*SPF
    for name in ('power','fixtures'):
        z=direct[name][i0:i1]
        pk=np.max(abs(z),axis=1)
        envelope=ndimage.maximum_filter1d(pk,round(.006*FS))
        factor=np.power(1+np.power(envelope/.271,4),-.202)
        # Smooth across oscillations. Delay-free gain, with a short release.
        factor=ndimage.uniform_filter1d(factor,round(.003*FS))
        z*=1-fade(1-factor,.004,.019)[:,None]
    # Smooth the close panel's highest peaks separately. Four-times
    # oversampling keeps the small added harmonics out of the alias band.
    j0=(s.events['COURT']['frame']-1)*SPF
    def round_peaks(name,left,right,knee):
        x=direct[name][left:right]
        z=signal.resample_poly(x,4,1,axis=0)
        y=z/(1+(z/knee)**4)**.25
        x+=fade(signal.resample_poly(y-z,1,4,axis=0),.012,.075)
    round_peaks('power',(s.events['B2']['frame']-1)*SPF,j0,.35)
    for name in ('power','fixtures'): round_peaks(name,j0,i1,.112)
    j0=(s.events['ESC_START']['frame']-1)*SPF
    j1=(s.events['ESC_SLIP']['frame']-1)*SPF

    # A brief perspective drop before the reveal, then the next phrase from the PA.
    breath=ride([(a-1.05,0),(a-.69,-8.7),(a-.50,-9.55),(a-.086,-9.5),(a+.083,0)])
    space=ampframes(amp(breath))
    for name,y in direct.items():
        y=filt(y,32,'highpass')
        y*=space[:,None]
        direct[name]=fade(y*amp(bus.get(name,0)),.032,.283).astype(F)
        audit(name,direct[name])
    round_peaks('escalator',j0,j1,.308)
    perspective.late(direct,s)
    perspective.open_hall(direct,s)
    # Preserve the individual foreground sounds as the steady beds thin.
    t0=s.cue['vents']; court=s.cue['table'][0]
    jam=ct.t(s.events['ESC_JAM']['frame'])
    contour=ride([(t0-.84,0),(t0+.29,1.54),(jam-.83,1.54),(jam-.22,.25),
        (jam+.56,.25),(jam+1.72,1.04),(a-1.51,1.04),(a-.87,0),
        (b,0),(b+.67,1.6),(court-.85,1.6),(court+1.32,0)])
    # Only foreground. The room, air handlers and PA keep their new tone.
    for key in ('machines','escalator','detail','fixtures','power'):
        direct[key]*=ampframes(amp(contour))[:,None]
    stores.finish(s,direct)
    # A stopped pawl leaves no return stroke. Keep acoustic flight time,
    # letting the first 28 ms pass before the click reaches the listener.
    end=(s.events['TICK_59']['frame']-1)*SPF
    t=np.arange(N-end)/FS
    for key,y in direct.items():
        if key=='atmosphere':gain=amp(-7.5*ramp(t,.004,.132))
        elif key=='clock':gain=1.-ramp(t,.082,.100)
        elif key=='reverb':gain=1.-ramp(t,.055,.100)
        else:gain=1.-ramp(t,.0,.096)
        y[end:]*=gain[:,None]
    return direct

def balance(s,direct):
    # Calibrate the eight bank windows to a rising 1.1 dB step. Iteration
    # compensates for de-correlated early reflections and the short limiter.
    labels=('ESC','B5','B4','B3','B2','B1','COURT','WEST')
    marks=np.array([s.events[key]['frame']-1 for key in labels])*SPF
    half=marks[1]-marks[0]
    stops=np.r_[marks,marks[-1]+half]
    section=slice(marks[0]-round(.09*FS),stops[-1]+round(.13*FS))
    # Give the near relay just enough HF headroom to survive the extra
    # presence boost in the very small speaker test. Keep the full body.
    click=(s.events['B2']['frame']-1)*SPF
    cut=slice(click,click+round(.103*FS))
    rel=np.arange(cut.stop-cut.start)/FS
    contour=(ramp(rel,.002,.021)*ramp(rel,.096,.056))[:,None]
    for y in direct.values():
        z=y[cut]
        z+=contour*(bell(z,2470,.84,-2.78)-z)
    z=sum(y[section] for y in direct.values())
    t=np.arange(len(z))+section.start
    nominal=amp(6.73)
    peaks=peak_envelope(z*nominal)
    crest=ndimage.maximum_filter1d(peaks,round(.0048*FS))
    aim=np.array([-15.48,-14.95,-14.42,-13.89,-13.36,-12.83,-12.30,-17.82])
    faders=np.zeros(len(marks))
    for step in range(8):
        knots=np.array([(j-.070*FS,j-.005*FS) for j in stops]).ravel()
        gains=np.repeat(np.r_[0.,faders,0.],2)[1:-1]
        mult=amp(np.interp(t,knots,gains)).astype(F)
        # The strong panel impulses and their first ceiling returns can
        # coincide. A short stereo bus compressor tucks just those overlaps
        # down into each bank's sustained ring. Keep the first bank open.
        phase=ramp(t,marks[1]-.16*FS,marks[1])
        phase*=ramp(t,marks[-1],marks[-1]-.09*FS)
        over=crest*mult/amp(-1.46)
        compression=ndimage.gaussian_filter1d(np.log1p(over**6),.00061*FS)*(-.1367)
        bus_gain=np.exp(compression*phase)
        mult*=bus_gain
        correction=amp(limiter(db(peaks*mult),0.))
        trial=z*(nominal*mult*correction)[:,None]
        actual=np.array([db(rms(trial[j-section.start:k-section.start])) for j,k in zip(marks,stops[1:])])
        faders+=np.clip(aim-actual,-1.8,1.8)
    print('bank trims',faders.round(2),'estimated RMS',actual.round(2),
          'relay bus peak compression dB',round(float(-db(bus_gain.min())),2))
    for y in direct.values():y[section]*=mult[:,None]
    return direct

def finish(s,premix,polish=True):
    # Keep the original f97 strike calibration to within 0.001 dB. The
    # quieter jam is an intentional reduction in integrated programme level.
    out,factors,stats=master(premix,locked_trim=6.820 if polish else None)
    j=(s.events['ESC_JAM']['frame']-1)*SPF
    region=slice(j-round(.62*FS),j+round(.69*FS))
    t=(np.arange(region.start,region.stop)-j)/FS
    reduction=3. if polish else 0.
    broad=reduction*ramp(t,-.62,-.29)*ramp(t,.69,.33)
    # Keep the local pre-impact reserve as well as the new dramatic ride.
    reserve=2.65
    local=reserve*ramp(t,-.022,-.0065)*ramp(t,.0255,.0075)
    shade=amp(-local-broad).astype(F)
    out[region]*=shade[:,None]
    factors[region]*=shade
    stats.update(jam_reserve_db=reserve,jam_ride_db=-reduction)
    return out,factors,stats

def mix(version,publish=False,polish=True):
    start=perf_counter()
    before=inputs()
    assembly=Path(os.environ.get('CT_MIX_ASSEMBLY',ROOT/'master')).resolve()
    assembly.relative_to((ROOT/'master').resolve())
    lamps=assembly/'lamps.json'
    lamp_hash=sha(lamps) if lamps.is_file() else None
    geometry=readjson(QC/'geometry.json')
    if geometry.get('assembly','master')!=assembly.relative_to(ROOT).as_posix():
        raise RuntimeError('Recalculate close passes for the named assembly before mixing.')
    program=prepare()
    if program['input']!=fingerprint():raise RuntimeError('program inputs changed during render')
    s=Stage()
    sources=effects(s,polish)
    direct=balance(s,premaster(s))
    s.log+=program['placements']
    premix=sum(direct.values())
    out,factors,stats=finish(s,premix,polish)
    print(stats,flush=True)
    post=profile(out)
    print(post,flush=True)
    assert out.shape==(N,2) and np.max(np.abs(out))<1
    if publish and (stats['max_reduction_db']>3. or post['estimated_dbtp']>-1.5 or abs(post['lufs']+16)>.5):
        raise RuntimeError('Review mastering before publishing')
    if before!=inputs():raise RuntimeError('timeline changed on disk during build. Re-run.')
    if any(sha(SOUND/'dry'/k)!=h for k,h in sources['dry_files'].items()):
        raise RuntimeError('dry library changed during build. Re-run.')
    if lamp_hash and sha(lamps)!=lamp_hash:raise RuntimeError('Lamp report changed during build. Re-run.')
    if publish and (sources['missing_events'] or sources['manifest_changes']):
        raise RuntimeError('run the FOLEY refresh for this event set before publishing')
    files=[]
    for name,y in direct.items():
        dest=STEMS/(name+'.wav')
        wav(dest,y*factors[:,None],'FLOAT')
        files.append((dest,'mix.py',name+' post-master stem'))
    dest=SOUND/('mix_'+version+'.wav')
    # TPDF dither on the final fixed point pass, at very low level.
    rng=np.random.default_rng(1996)
    quant=np.round(out.astype(float)*(2**23)+rng.random(out.shape)-rng.random(out.shape))/(2**23)
    quant[[0,-1]]=0.
    wav(dest,quant)
    files.append((dest,'mix.py','master print '+version))
    if publish:
        final=SOUND/'final_mix.wav'
        wav(final,quant)
        files.append((final,'mix.py','master print for picture'))
        assert sha(final)==sha(dest)
    ledger(files)
    report=dict(version=version,published=publish,date=datetime.now().isoformat(timespec='seconds'),
        print_sha256=sha(dest),sources=before,effects=sources,program_input=program['input'],
        camera=program['camera'],master=stats,output=post,stems=list(direct),
        seconds_elapsed=round(perf_counter()-start,2))
    report['foreground_pass']=polish
    report['assembly']=assembly.relative_to(ROOT).as_posix()
    report['geometry_hash']=sha(QC/'geometry.json')
    report['master_lamp_report']=lamp_hash
    s.report()
    writejson(QC/(version+'_placement.json'),s.log)
    writejson(QC/(version+'.json'),report)
    writejson(QC/'last_build.json',report)
    print('Wrote',dest,'elapsed',report['seconds_elapsed'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('version')
    p.add_argument('--publish',action='store_true')
    p.add_argument('--previous-focus',action='store_true',help='Keep the v4b foreground balance for comparison')
    args=p.parse_args()
    mix(args.version,args.publish,not args.previous_focus)

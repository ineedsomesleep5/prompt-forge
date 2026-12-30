"""Check the real shot against event onsets; keep absent or ambiguous picture evidence separate."""
from check import *
import re
from optics import Tracker
from PIL import Image,ImageDraw,ImageFont
import cv2
cv2.setNumThreads(1)
from scipy.spatial.transform import Rotation

W,H=384,216
def index_frames(path):
    files={}
    for p in path.glob('*'):
        found=re.match(r'^(?:f|frame_?)?(\d{4})\.(?:png|jpg|jpeg)$',p.name,re.I)
        if found and 0<int(found[1])<=ct.F_END: files[int(found[1])]=p
    return files

def luma(path):
    img=cv2.imread(str(path),cv2.IMREAD_COLOR)
    if img is None:raise OSError(path)
    x=cv2.resize(img,(W,H),interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(F),x
def project(camera,frame,point):
    rec=camera['frames'][frame-1]
    assert rec['f']==frame
    rot=Rotation.from_quat(np.roll(rec['quat'],-1))
    right,up,back=rot.inv().apply(np.asarray(point)-np.array(rec['pos']))
    if back>=-.001:return None
    pix=rec['lens']/camera['sensor']*W/-back
    return np.array([W*.5+right*pix,H*.5-up*pix,pix])
# Read the faint streak during the pull-away on a polar grid. Reject
# incomplete annuli where the hand is leaving the top of the camera frame.
def angle_photo(img):
    rad=np.arange(47,139,2,dtype='f')[:,None]
    theta=np.linspace(-27.,27.,217,dtype='f')[None,:]
    ang=np.radians(theta)
    x=200-rad*np.sin(ang);y=200-rad*np.cos(ang)
    blue,green,red=cv2.split(cv2.remap(img,x,y,cv2.INTER_LINEAR))
    good=(green>10.)&(red>14.)
    rows=good.mean(axis=1)>.98
    if rows.sum()<8:return
    excess=((red-green)/(red+green+36))[rows]
    profile=np.median(excess-np.median(excess,axis=1)[:,None],axis=0)
    strength=np.max(profile)
    votes=np.maximum(0,profile-.6*strength)**2
    if strength>.028 and votes.sum()>0:return round(float(np.sum(votes*theta[0])/np.sum(votes)),3),round(float(strength),3),int(rows.sum())

def motion_hand(path,index,camera,stop=None):
    # Rectify to the world-space clock face using the actual camera transform.
    # The red hand's direction above the centre is insensitive to the shiver of the camera.
    half=ct.DIAL_R
    center=np.array(ct.CLOCK)-np.array([ct.CLOCK_HALF+.012,0,0])
    out={}
    for f in sorted(index):
        if f>(stop or ct.f(ct.BEATS['strike'][0])+5):break
        img=cv2.imread(str(index[f]))
        close=f<=ct.f(ct.BEATS['strike'][0])+5
        # Farther back, rectify on the sweep needle's plane rather than
        # the close-up reference through the dial glass.
        origin=center if close else np.array(ct.CLOCK)-[ct.CLOCK_HALF+.02325,0,0]
        corners=[project(camera,f,origin+[0,j*half,k*half]) for j,k in [(1,1),(-1,1),(-1,-1),(1,-1)]]
        if any(p is None for p in corners):continue
        src=np.float32([p[:2] for p in corners])
        src*=np.array([img.shape[1]/W,img.shape[0]/H])
        dst=np.float32([[0,0],[400,0],[400,400],[0,400]])
        m=cv2.getPerspectiveTransform(src,dst)
        dial=cv2.warpPerspective(img,m,(400,400)).astype(F)
        if not close:
            reading=angle_photo(dial)
            if reading:out[f]=reading[0]
            continue
        b,g,r=cv2.split(dial)
        Y,X=np.mgrid[:400,:400]
        mask=((200-Y)>37)&((200-Y)<152)&(X>117)&(X<225)
        redness=np.maximum(r-1.35*g-7,0)*mask*(r>1.4*b)
        if np.count_nonzero(redness)>14:
            ang=np.degrees(np.arctan2(200-X,200-Y))
            out[f]=round(float(np.sum(ang*redness)/np.sum(redness)),3)
    return out
def average_region(x,box):
    if box is None:return None
    col,row,r=box
    c,r0=int(round(col)),int(round(row))
    half=int(np.clip(.64*r,9,75))
    if c<0 or c>=W or r0<0 or r0>=H:return None
    patch=x[max(0,r0-half):r0+half,max(0,c-half):c+half]
    return float(np.mean(patch))
def mean_strength(x):
    # Robust whole-image brightness statistic plus stronger light changes over part of the frame.
    delta=np.abs(x)
    return round(float(x.mean()),4),round(float(delta.mean()),4),round(float(np.mean(delta>35)),5)
def rows_for(frames,ev,camera,tracker):
    needed={}
    for e in ev:
        for j in range(e['frame']-6,e['frame']+7):needed.setdefault(j,[]).append(e)
    # Cut the raw image count down to luma and region time series immediately.
    stats={}; regions={};last_f=-1;prev=None
    shutdown=[e['frame'] for e in ev if e['type']=='bank_off']
    falling={};prev_hall=None
    for i,p in sorted(frames.items()):
        try:y,color=luma(p)
        except OSError:continue
        tracker.update(i,y)
        if shutdown and min(shutdown)-ct.FPS<=i<=max(shutdown)+ct.FPS:
            # At the cup the far hall occupies the upper half. Keep the RGB
            # darkening signal when a faded coloured lamp is too soft for a
            # tracked bulb edge and broader exposure drift raises average luma.
            hall=cv2.GaussianBlur(color[:H//2].astype(F),(0,0),1.2)
            if prev_hall is not None and last_f==i-1:
                falling[i]=round(float(np.maximum(0,(prev_hall-hall).max(axis=2)-8).mean()),6)
            prev_hall=hall
        y=cv2.GaussianBlur(y,(3,3),.73)
        differences=mean_strength(y-prev) if last_f==i-1 else (None,None,None)
        stats[i]=[round(float(y.mean()),3),*differences]
        for e in needed.get(i,[]):
            p=project(camera,i,e['pos'])
            lum=average_region(y,p)
            if lum is not None:
                regions.setdefault(e['id'],{})[i]=round(lum,4)
        prev=y;last_f=i
    pulses={}
    for i,value in falling.items():
        base=[falling[j] for j in range(i-6,i) if j in falling]
        if len(base)<5 or i+1 not in falling:continue
        mid=float(np.median(base))
        deviation=float(1.4826*np.median(abs(np.array(base)-mid)))
        threshold=max(mid*1.65,mid+3.5*deviation,mid+.12)
        if value>threshold and value>falling.get(i-1,value) and value>=falling[i+1]:
            pulses[i]=dict(response=value,baseline=round(mid,5),threshold=round(threshold,5))
    return stats,regions,dict(signal=falling,peaks=pulses,
        method='Far hall upper half of frame, residual RGB darkening after blur and 8-code suppression. Independent peaks above local 6-frame median by at least 65%, 3.5 robust sigma, and 0.12 code per pixel. Shared light or motion may contribute.')

def print_info():
    label=os.environ.get('CT_CHECK_PRINT')
    if label and not re.fullmatch(r'[A-Za-z0-9_.-]+',label):raise ValueError('Invalid print name')
    return readjson(QC/((label if label else 'last_build')+'.json'))

def placements():
    meta=print_info()
    saved=QC/(meta['version']+'_placement.json')
    if saved.exists():return readjson(saved)
    if readjson(QC/'last_build.json')['version']!=meta['version']:raise ValueError('No archived source log')
    return readjson(QC/'placement.json')

def matching_timeline(meta):
    # Always measure the common camera and cues used for this print. CAMERA
    # publishes byte-exact copies in the assembly for historical preview reads.
    root=ROOT/meta.get('assembly','master')
    selected={}
    for name in ('events.json','camera.json'):
        selected[name]=next((p for p in (COMMON/name,root/name)
            if p.is_file() and sha(p)==meta['sources'][name]),None)
        if selected[name] is None:raise RuntimeError('No matching shared input for picture check: '+name)
    return readjson(selected['events.json'])['events'],readjson(selected['camera.json']),{
        k:p.relative_to(ROOT).as_posix() for k,p in selected.items()}

def scan(folder,tag,span=None):
    files=index_frames(folder)
    if span:
        lo,hi=span
        if not 1<=lo<=hi<=ct.F_END:raise ValueError(span)
        files={f:path for f,path in files.items() if lo<=f<=hi}
    if not files:raise ValueError('No frame images in '+str(folder))
    reference=print_info()
    ev,camera,selected=matching_timeline(reference)
    lamp_file=ROOT/reference.get('assembly','master')/'lamps.json'
    lamp_sha=sha(lamp_file) if lamp_file.exists() else None
    tracker=Tracker(ev,readjson(lamp_file) if lamp_sha else [],camera,project)
    stats,regions,hall=rows_for(files,ev,camera,tracker)
    writejson(QC/(tag+'_hall.json'),hall)
    files={k:p for k,p in files.items() if k in stats}
    if not files:raise ValueError('No decodable frame images')
    tracking=tracker.finish()
    tracking['master_lamp_sha256']=lamp_sha
    writejson(QC/(tag+'_lamps.json'),tracking)
    last_clock=next(e['frame'] for e in ev if e['id']=='COURT')
    angles=motion_hand(folder,files,camera,last_clock+3)
    log=placements()
    meta=print_info()
    by_id={}
    for row in log:
        if row['id'] not in by_id or row['priority']:
            by_id[row['id']]=row
    beats=moments()
    at_frame=last_clock
    visual_types=('bank','bank_off','tube','crt','neon','mercury','bulb','halogen','sign','flash','cabinet','led','exit','arrow')
    hero_ids=['CLOCK_SHIVER','TICK_02','TICK_03','TICK_04','CONTACTOR','CONTACTOR2','DIRECTORY','FOOD_ARROW','ESC_START',
        'ESC_JAM','ESC_SLIP','ESC_RUN','PALM','RECORD','TV','TV_01','ARCADE','FASHION','TURNTABLE','FAN','CUP_PAPER']
    hero_ids.extend(e['id'] for e in ev if e['type']=='tick' and e['frame']<=last_clock)
    incident=[]
    details=[]
    fields=['id','type','event_frame','onset_ms','audio_offset_f','audio_event_test','picture_test',
      'picture_frame','audio_minus_picture_f','measurement','whole_frame_jump','roi_jump','projected','note','lamp_first_vote','lamp_tested','lamp_frame_votes']
    rows=[]
    for e in ev:
        key=e['id']; f=int(e['frame']); role=e['type']
        hit=by_id.get(key); recorded=hit is not None
        onset=hit['onset_ms'] if recorded and hit['priority'] else None
        delta=round(float(hit['frame']-f+onset*.001*ct.FPS),4) if onset is not None else None
        gate='within_frame' if delta is not None and abs(delta)<=1 else (
            'offset' if delta is not None else ('bed_or_transport' if recorded or key in ('MUSIC_SAG','MUSIC_STOP') else 'unmapped'))
        note=''; frame=None; kind=''; roi=regions.get(key,{})
        jump=stats.get(f,[None]*4)[1]
        d=round(roi[f]-roi[f-1],3) if {f,f-1}<=set(roi) else None
        status='no discrete light cue'
        if f not in stats or (f-1) not in stats:
            status='missing frame pair' if f!=1 else 'already present'
        elif (role in ('tick','shiver') or key=='CONTACTOR') and f<=at_frame and f in angles and (f-1) in angles:
            # The contactor shakes the hand. Detect the first movement, and
            # report the larger rebound separately. Test against local drift.
            ang={k:abs(angles[k]-angles[k-1]) for k in range(f-2,f+3) if k in angles and (k-1) in angles}
            peak=max(ang,key=ang.get)
            drift=[abs(angles[k]-angles[k-1]) for k in range(f-6,f-1) if k in angles and k-1 in angles]
            floor=max(.21 if role!='tick' else 1.2,4*np.median(drift) if drift else .5)
            if ang[peak]>.66 and ang[peak]>floor:
                frame=min(k for k in ang if ang[k]>floor)
                status='clock hand motion'
            else:status='ambiguous motion'
            kind='contact shiver' if key=='CONTACTOR' else 'red hand angle'
            note='max change %.2f deg at f%d, onset threshold %.2f deg'%(ang[peak],peak,floor)
        elif role in visual_types or key in tracking['summary']:
            # First response above local background, NOT the brightest eventual flicker.
            # A coloured tube can illuminate the wall even when the source itself is off screen.
            sign=-1 if role=='bank_off' else 1
            rise={k:sign*stats[k][1] for k in range(f-4,f+4) if k in stats and stats[k][1] is not None}
            near={k:sign*(roi[k]-roi[k-1]) for k in range(f-4,f+4) if k in roi and k-1 in roi}
            status='ambiguous or occluded'
            notes=[]
            for label,data,min_delta in [('projected region',near,3.1),('whole frame',rise,1.9)]:
                baseline=np.array([data[v] for v in (f-4,f-3,f-2,f-1) if v in data])
                if len(baseline)<3 or f not in data:continue
                center=np.median(baseline); sigma=1.48*np.median(abs(baseline-center))
                threshold=max(min_delta,2.65*sigma)
                detected=[k for k in range(f-1,f+4) if k in data and data[k]-center>=threshold and data[k]>.1]
                if not detected:continue
                candidate=min(detected)
                notes.append('%s first rise at %d'%(label,candidate))
                if frame is None or abs(candidate-f)<abs(frame-f):
                    frame=candidate;kind=label
                if frame==f:break
            if frame is not None:
                status='local brightness' if kind=='projected region' else 'shared brightness'
            note=' / '.join(notes)
        loc=tracking['summary'].get(key,{})
        if loc.get('clear'):
            frame=loc['first_vote']
            kind='tracked fixture'
            status='bulb-region brightness'
            note=('first changes '+str(loc['votes'])+' / '+note).strip(' /')
        if role=='bank_off' and frame is None and status!='missing frame pair':
            peaks=[j for j in range(f-1,f+3) if j in hall['peaks']]
            if len(peaks)==1:
                frame=peaks[0];kind='shared far-hall drop';status='shared brightness'
                note+=' / colour loss in the upper half of the shot'
        pic_offset=round(f+delta-frame,4) if frame is not None and delta is not None else None
        rows.append([key,role,f,onset,delta,gate,status,frame,pic_offset,kind,jump,d,f in roi,note,loc.get('first_vote'),loc.get('tested'),loc.get('votes')])
        if key in hero_ids or role in ('bank','bank_off','flash') or key in ('TICK_57','TICK_58','TICK_59'):
            incident.append(dict(zip(fields,rows[-1])))
        elif role in ('crt','ring','cabinet','neon','sign','led','arrow') or key in (
            'THREAD_SNAP','DUST_SLIDE','TV_BLADE','FASHION_BLADE','ARCADE_BLADE','LISTEN','ROCKET',
            'ROCKET_MOTOR','CLAW','SPINNER','BOOTH_STRIP','CUP_PAPER','CHAIR_L','CHAIR_R'):
            details.append(dict(zip(fields,rows[-1])))
    text=io.StringIO()
    writer=csv.writer(text,lineterminator='\n')
    writer.writerow(fields);writer.writerows(rows)
    write(QC/(tag+'_sync.csv'),text.getvalue())
    # Report visible centre independently of any patch brightness. A projected
    # source can still be obscured, tiny or reflected off the edge of the frame.
    lookup={e['id']:e for e in ev}
    for row in incident:
        event=lookup[row['id']]
        f=event['frame']
        def visible(i):
            p=project(camera,i,event['pos'])
            return p is not None and 0<=p[0]<W and 0<=p[1]<H
        shown=next((i for i in range(f,min(ct.F_END+1,f+ct.FPS*2+1)) if visible(i)),None)
        row['centre_projects_at']=shown
        row['centre_offscreen']=shown!=f
    samples=[e for e in incident if e['audio_minus_picture_f'] is not None]
    late=[e['id'] for e in samples if abs(e['audio_minus_picture_f'])>1]
    linked=lamp_file.with_name('build.json')
    shared=readjson(linked).get('shared',{}) if linked.exists() else {}
    assembly_match={k:shared.get(k)==meta['sources'].get(k) for k in ('camera.json','events.json','ct.py')}
    changed=[k for k,v in meta['sources'].items() if inputs().get(k)!=v]
    evidence=dict(folder=str(folder),frame_count=len(stats),audio=meta['version'],camera=camera['version'],
        assembly=meta.get('assembly','master'),print_matches_assembly=assembly_match,changed_live_inputs=changed,
        matched_common_timeline=selected,
        missing_audio_ids=[r[0] for r in rows if r[5]=='unmapped'],hero_picture_evidence_missing=[r['id'] for r in incident if r['audio_minus_picture_f'] is None],
        current_audio_inputs=(meta['sources']==inputs()),lamp_sha_matches_mix=meta.get('master_lamp_report')==lamp_sha,clock_angles=angles,measured_heroes=len(samples),
        hero_count=len(incident),hero_candidates_outside_frame=late,heroes=incident,
        detail_count=len(details),detail_candidates=[r for r in details if r['audio_minus_picture_f'] is not None],
        limitation='Brightness can be shared, delayed by a warm-up or hidden. An absent comparison is never a pass. Audio-event offsets use isolated direct attacks, beds excluded.')
    writejson(QC/(tag+'_picture.json'),evidence)
    writejson(QC/(tag+'_light.json'),stats)
    print(len(files),'frames;',len(samples),'of',len(incident),'hero images with candidate brightness/motion;',late,'to inspect')
    for r in samples:
        print(r['id'],r['event_frame'],r['picture_frame'],r['audio_minus_picture_f'],r['measurement'])
    return files,stats

def timeline(folder,files,stats,tag):
    meta=print_info()
    source=SOUND/('mix_'+meta['version']+'.wav')
    final=snd(source)
    # One horizontal pixel per frame. Summed energy, not an arithmetic dB average.
    def curve(y,duration=.40):
        e=np.mean(weight(y).reshape(ct.F_END,SPF,-1)**2,axis=1).sum(axis=1)
        n=round(ct.FPS*duration)
        return lufs(np.convolve(e,np.ones(n)/n,mode='same'))
    full=curve(final)
    saved=QC/(meta['version']+'_plot_curves.json')
    if saved.is_file():
        data=readjson(saved)
        assert data['sha']==meta['print_sha256']
        bed,room=map(np.asarray,(data['bed'],data['room']))
    else:
        folder=STEMS
        if readjson(QC/'last_build.json')['version']!=meta['version']:
            if not meta.get('stem_directory'):raise ValueError('No matching archived stem curves')
            folder=SOUND/meta['stem_directory']
            folder.resolve().relative_to(SOUND.resolve())
            for key in ('music','atmosphere','plant'):
                if sha(folder/(key+'.wav'))!=meta['stem_sha'][key]:raise ValueError('Archive stem mismatch')
        bed=curve(snd(folder/'music.wav'))
        room=curve(snd(folder/'atmosphere.wav')+snd(folder/'plant.wav'))
        writejson(saved,dict(sha=meta['print_sha256'],bed=bed.tolist(),room=room.tolist()))
    peak=db(np.max(abs(final).reshape(ct.F_END,-1),axis=1))
    secx=ct.FPS
    x0=72; x1=x0+ct.F_END
    img=Image.new('RGB',(x1+36,757),'#10191C')
    d=ImageDraw.Draw(img)
    white='#EBE8DD'; dim='#A4B7B8'; aurora='#74D2BF'; sun='#FFB78F'; gray='#243438'; blue='#84B8FF'
    def text(x,y,txt,size=14,c=white,anchor='la'):
        d.text((x,y),str(txt),font=ImageFont.load_default(size),fill=c,anchor=anchor)
    text(x0,22,'CLOSING TIME',29)
    text(x0+245,30,'PICTURE AND SOUND    /    '+tag.upper().replace('_',' '),16,aurora)
    text(x1,33,source.name+'    |    '+str(len(stats))+' rendered frames    |    24 fps',14,dim,'ra')
    for i in range(10):
        target=round((i+.5)*ct.F_END/10)
        n=min(files,key=lambda x:abs(x-target))
        x=x0+i*144
        if abs(n-target)>70:continue
        with Image.open(files[n]) as im: thumb=im.convert('RGB').resize((143,81),Image.Resampling.LANCZOS)
        img.paste(thumb,(x,67))
        text(x+4,154,'f%04d   /   %.2f s'%(n,ct.t(n)),12,dim)
    for j in range(0,ct.F_END+1,secx):
        x=x0+j
        major=j%(5*secx)==0
        d.line((x,220,x,658),fill='#385156' if major else '#172629',width=1)
        if major: text(x,667,str(j//secx)+'s',13,dim,'ma')
    y0=239
    def py(v):return round(y0-5.*np.clip(v,-60,0))
    for v in range(0,-61,-10):
        y=py(v);d.line((x0,y,x1,y),fill=gray)
        text(x0-11,y,str(v),12,dim,'rm')
    def graph(points,col,width=2):
        d.line([(x0+j,py(v)) for j,v in enumerate(points)],fill=col,width=width)
    graph(peak,'#495C60',1)
    graph(room,blue,2)
    graph(bed,sun,2)
    graph(full,aurora,2)
    for t,word,col in [(0,'Clock',white),(ct.t(ct.f(ct.BEATS['strike'][0])),'Strike',white),
        (ct.BEATS['court'][0],'Tape',sun),(ct.BEATS['tv'][0],'TVs',white),
        (ct.BEATS['arcade'][0],'Arcade',white),(ct.BEATS['escalator'][0],'Escalator',white),
        (ct.BEATS['hero'][0],'Wide',sun),(ct.BEATS['food'][0],'Food court',white),
        (ct.BEATS['table'][0],'Cup',white),(ct.BEATS['shutdown'][0],'Power loss',white),
        (ct.t(next(e['frame'] for e in matching_timeline(meta)[0] if e['id']=='MUSIC_STOP')),'Ticks',white)]:
        p=x0+round(t*ct.FPS)
        text(p+4,197,word,13,col)
        d.line((p,216,p,231),fill=col,width=1)
    text(x0-11,220,'dB',12,dim,'ra')
    d.line((x0,565,x1,565),fill=gray);d.line((x0,658,x1,658),fill=gray)
    limit=max(85.,max(z[0] for z in stats.values()))
    text(x0-11,581,'Luma',12,dim,'ra')
    for f,values in stats.items():
        p=x0+f-1
        y=658-round(80*values[0]/limit)
        d.line((p,y,p,658),fill='#435F62')
        d.point((p,y),fill='#DFE4DF')
    for x,label,color in [(x0,'Stereo mix',aurora),(x0+140,'Ceiling PA',sun),(x0+290,'Air and hum',blue),(x0+463,'Sample peak',dim)]:
        d.line((x,709,x+19,709),fill=color,width=3)
        text(x+25,701,label,14,color)
    text(x1,701,'400 ms K-weighted loudness in LUFS    /    peak in dBFS    /    mean picture luma',14,dim,'ra')
    text(x0,731,'Frame measurements only. Blank columns indicate missing frames.',12,dim)
    img.save(QC/(tag+'_timeline.png'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('tag')
    p.add_argument('--span',nargs=2,type=int,metavar=('FIRST','LAST'))
    args=p.parse_args()
    folder=args.folder.resolve()
    files,stats=scan(folder,args.tag,args.span)
    timeline(folder,files,stats,args.tag)

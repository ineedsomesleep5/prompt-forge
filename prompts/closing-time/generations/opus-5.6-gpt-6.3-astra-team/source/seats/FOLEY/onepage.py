"""A timed sound map for the published WAV. Run from the project after MIX publishes.
Full SHA-256 checks prevent mixing the previous print with newly changed cue timings.
"""
from pathlib import Path
import io, sys, hashlib, json, os
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
QC=ROOT/'sound'/'qc'
CHECKS=BASE/'checks'
sys.path.insert(0,str(BASE.parent/'MIX'))
import meter
import soundfile as sf
import numpy as np
from scipy import fft
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_text('utf-8-sig'))
def fetch(test=False):
    if test:
        q=read(QC/'last_build.json')
        wav=QC.parent/('mix_'+q['version']+'.wav')
    else:
        wav=QC.parent/'final_mix.wav'
    data=wav.read_bytes()
    fingerprint=sha(data)
    if not test:
        for p in [QC/'last_build.json',*sorted(QC.glob('*.json'),key=lambda p:-p.stat().st_mtime)]:
            if not p.exists() or p.stat().st_size>2_000_000:continue
            item=read(p)
            if isinstance(item,dict) and item.get('published') and item.get('print_sha256')==fingerprint:
                q=item
                break
        else:raise RuntimeError('No published QC record matches final_mix.wav. Re-run after MIX publishes.')
    assert q['print_sha256']==fingerprint
    x,sr=sf.read(io.BytesIO(data),dtype='float32',always_2d=True)
    assert sr==48000 and x.shape==(sr*60,2)
    q['read_lufs']=meter.measure(x)
    assert abs(q['read_lufs']-q['output']['lufs'])<.03
    evhash=q['sources']['events.json']
    origin=(ROOT/'common'/'events.json')
    if q.get('assembly'):
        baked=(ROOT/str(q['assembly'])/'events.json').resolve()
        if baked.is_relative_to(ROOT) and baked.is_file() and sha(baked.read_bytes())==evhash:
            origin=baked
    events=origin.read_bytes()
    if sha(events)!=evhash:raise RuntimeError('No CAMERA cue sheet matches the WAV. Re-run after MIX publishes.')
    doc=json.loads(events.decode('utf-8-sig'))
    fps=doc['fps']
    assert fps==24
    sec=read(ROOT/'master'/'sections.json')
    # F's three retained handles move the production transition to f868.
    review=ROOT/'master'/'v2lock'/'audit'/'review_timeline.json'
    if review.exists() and q['version']=='v6':
        cut=read(review)
        assert cut['override']==sha((ROOT/'frames'/'fg_override.json').read_bytes())
        sec=cut['sections']
    frames={e['id']:e['frame'] for e in doc['events']}
    sections={k:((row['first']-1)/fps,row['last']/fps) for k,row in sec.items()}
    assert list(sections)=='A B C D E F G H'.split()
    assert [a for a,z in sections.values()]+[60]==[0]+[z for a,z in sections.values()]
    return q,x,frames,sections,wav
def markers(frames,sections):
    groups=[]
    def put(label,kind,*ids):
        for k in ids:assert k in frames,k
        groups.append((label,kind,sorted(set((frames[k]-1)/24 for k in ids)),ids))
    def series(label,kind,prefix):
        put(label,kind,*(k for k in frames if k.startswith(prefix)))
    def border(label,sec):groups.append((label,'scene',[sections[sec][0]],['Start of '+sec]))
    put('Drip','detail','DRIP_01')
    put('Contactor','power','CONTACTOR','CLOCK_SHIVER')
    put('Dust','detail','DUST_SLIDE')
    put('Ticks','detail','TICK_02','TICK_03','TICK_04')
    put('Thread','detail','THREAD_SNAP')
    put('Banks','power','ESC','B5','B4','B3','B2','B1')
    if 'DIRECTORY' in frames:put('Directory','power','DIRECTORY')
    put('Court','power','COURT')
    put('West','power','WEST')
    put('PA starts','scene','MUSIC_START')
    series('Fountain','power','FOUNTAIN_')
    put('Air','detail','HVAC')
    put('Leaves','detail','PALM_RUSTLE')
    put('Grit','detail','GRIT')
    put('Camera','motion','SECURITY')
    put('Records','power','RECORD','RECORD_SIGN_01')
    if 'VINYL' in frames:put('Vinyl','detail','VINYL')
    put('Receipt','detail','RECEIPT')
    put('Spinner','motion','SPINNER')
    put('TV sign','power','TV','TV_SIGN_01')
    put('TV screens','motion',*(k for k in frames if k.startswith('TV_') and k[3:].isdigit()))
    put('Fashion','power','FASHION','FASHION_SIGN_01')
    put('Platter','motion','TURNTABLE')
    if 'FASHION_RIBBON' in frames:put('Ribbon','detail','FASHION_RIBBON')
    put('Arcade','power','ARCADE')
    series('Games','motion','CAB_')
    put('Claw','motion','CLAW')
    put('Ride','motion','ROCKET','ROCKET_MOTOR')
    put('Dust','detail','ROCKET_DUST')
    put('Motor','motion','ESC_START')
    put('Leaves','detail','ESC_LEAVES')
    put('Jam','motion','ESC_JAM')
    put('Slip','motion','ESC_SLIP')
    put('Run','motion','ESC_RUN')
    put('Cup rustle','detail','ESC_CUP')
    put('Charge','power','BOOTH_CHARGE')
    series('Four flashes','power','BOOTH_FLASH_')
    put('Rail','motion','ESC_RAIL')
    put('Strip','detail','BOOTH_STRIP')
    border('Wide','F')
    if 'FOOD_ARROW' in frames:put('Arrow','power','FOOD_ARROW')
    put('Relay','power','CONTACTOR2')
    put('Food banks','power','F1','F2','F3')
    put('Palm','power','PALM')
    series('Fronds','detail','FROND_')
    series('Menus','power','MENU_')
    put('Fan','motion','FAN')
    put('Buzz','detail','MENU_05')
    for k,s in [('CHAIR_L','Chair L'),('CHAIR_R','Chair R')]:
        if k in frames:put(s,'detail',k)
    if 'CHAIR_CREAK' in frames:put('Oak creak','detail','CHAIR_CREAK')
    for drop in ('TABLE_DRIP','DRIP_TABLE','TABLE_DROP'):
        if drop in frames:put('Table drop','detail',drop)
    put('Drip','detail','DRIP_11')
    border('Table + lamp','H')
    put('Cup seam','detail','CUP_PAPER')
    series('Power down','power','OFF_')
    series('Coffee rings','detail','RING_')
    put('Tape slows','scene','MUSIC_SAG')
    put('PA stops','scene','MUSIC_STOP')
    put('Last ticks','detail','TICK_57','TICK_58','TICK_59')
    return sorted(groups,key=lambda row:row[2][0])
def lcurve(x):
    # 400 ms centred windows. Show only whole windows, sampled every 1/48 s.
    power=np.sum(meter.weight(x)**2,axis=1,dtype=np.float64)
    cs=np.insert(np.cumsum(power),0,0.)
    samples=np.arange(9600,len(x)-9599,1000)
    y=meter.lufs((cs[samples+9600]-cs[samples-9600])/19200)
    return samples/48000,y
def patch(x,w,h):
    """Two resolutions. No energy from outside the current section and no local normalization.
    A full-scale coherent sine in both channels would be 0 dB at the centre of an FFT bin.
    """
    centres=np.linspace(0,len(x)-1,w).round().astype('int64')
    y=np.geomspace(16000,55,h)
    levels=np.empty((h,w),dtype='f4')
    for n,rows in [(8192,y<800),(2048,y>=800)]:
        a=np.pad(x,((n//2,n//2),(0,0)))
        window=np.hanning(n).astype('f4')
        hz=y[rows]
        lo=np.maximum(1,np.floor(hz/1.026*n/48000).astype(int))
        hi=np.maximum(lo+1,np.ceil(hz*1.026*n/48000).astype(int))
        for j in range(0,w,90):
            idx=centres[j:j+90,None]+np.arange(n)[None,:]
            spec=fft.rfft(a[idx]*window[None,:,None],axis=1,workers=1)
            power=np.mean(np.abs(spec)**2,axis=2)*(2/window.sum())**2
            vals=np.array([np.max(power[:,u:v],axis=1) for u,v in zip(lo,hi)])
            levels[rows,j:j+len(idx)]=10*np.log10(1.e-14+vals)
    return levels
PLAN={
'A':('Clock','A water drop, then a distant switch. Two ticks cut through the still air. The third meets the first bank as the view opens.'),
'B':('The banks','Six relays approach. The next hits overhead. The last lands behind us as the ceiling speakers wake.'),
'C':('Records and TVs','A receipt flutters and the display turns. Neon spits, then rows of glass screens thump and hiss.'),
'D':('Fashion and arcade','A slow turntable gives way to game cabinets, the claw mechanism and a small rocket ride.'),
'E':('Escalator and booth','The drive catches on leaves, slips and runs. Four flashes snap, a strip feeds out, then the hall takes a breath.'),
'F':('The wide view','Music spreads across the hall. The old horns should sound thin on their own and broad together. A relay pulls us toward the food court.'),
'G':('Food court','Palm tubes catch in quick steps. Menus buzz. A fan ticks over. Two chair legs pass close, left then right.'),
'H':('The table','A drop, lamp hiss and paper at the cup. Ten banks fall away. The tape slows. Three ticks remain, then silence.')}


def section_note(k,frames):
    title,copy=PLAN[k]
    if k=='C' and 'VINYL' in frames:copy='A stylus crackles close by. After a gap in the hall, glass screens thump in rows. A faint high whine hangs above them.'
    if k=='D' and 'FASHION_RIBBON' in frames:copy='A quiet display motor and a satin ribbon. Then the arcade fills the room with game cabinets and a rocking ride.'
    if k=='G' and 'CHAIR_CREAK' in frames:copy='The palm flashes and the menus buzz. A single wooden chair creaks on the far left. One drop hits a tabletop.'
    if k=='H' and 'CHAIR_CREAK' in frames:copy='A soft hiss and a paper seam. Ten banks fall away. The tape slows. The final tick catches without a return, then only air.'
    return title,copy
W,H=3264,2392
BG='#0b191f'
WHITE='#f5f3e9'
MUTED='#afc7ca'
AQUA='#76e6d3'
GOLD='#ffd185'
GRID='#355056'
COL={'power':GOLD,'detail':'#a3d7fa','motion':'#edac98','scene':AQUA}
colors=np.array([[7,17,25],[23,43,63],[32,77,93],[43,137,148],[100,198,176],[236,223,150],[252,152,73],[255,244,218]])
D_MIN,D_MAX=-88,-20
def ink(values):
    x=np.linspace(D_MIN,D_MAX,len(colors))
    return Image.fromarray(np.stack([np.interp(values,x,c) for c in colors.T],axis=2).astype('u1'))
@lru_cache(maxsize=None)
def font(face='body',size=22):
    name={'mono':'consola','bold':'seguisb','body':'segoeui','title':'georgia','large':'seguisb'}[face]
    return ImageFont.truetype(name+'.ttf',size)
def secs(t):return ('%.3f'%t).rstrip('0').rstrip('.')
def render(q,x,frames,sections,groups,tm,lv,test=False):
    pic=Image.new('RGB',(W,H),BG)
    d=ImageDraw.Draw(pic)
    def text(x,y,msg,size=23,col=WHITE,face='body',a='la'):
        d.text((x,y),msg,font=font(face,size),fill=col,anchor=a)
    def lines(x,y,copy,width,size=25,limit=3):
        while size>17:
            split=[]
            s=''
            for word in copy.split():
                trial=(s+' '+word).strip()
                if font('body',size).getlength(trial)>width:
                    split.append(s);s=word
                else:s=trial
            split.append(s)
            if len(split)<=limit:break
            size-=1
        assert len(split)<=limit
        for i,row in enumerate(split):text(x,y+i*(size+6),row,size,'#d1dfdf')
    def line(x0,y0,x1,y1,c=GRID,w=1):d.line((x0,y0,x1,y1),fill=c,width=w)
    L,R=110,W-110
    text(L,37,'CLOSING TIME',68,WHITE,'title')
    text(L+592,61,'/   SOUND MAP',34,AQUA,'bold')
    text(L,137,('WORK PRINT    ' if test else 'STEREO PRINT    ')+q['version'].upper()+'    /    48 kHz    /    24 FPS    /    60 s',25,MUTED,'mono')
    for px,num,label in [(1560,f"{q['read_lufs']:.2f}",'INTEGRATED LUFS'),(2110,f"{q['output']['estimated_dbtp']:.2f}",'PEAK  /  dBTP'),(2620,f"{q['master']['max_reduction_db']:.2f}",'MAX LIMITING  /  dB')]:
        text(px,33,num.replace('-','−'),64,WHITE,'large')
        text(px,125,label,24,MUTED,'mono')
    line(L,201,R,201,w=2)
    text(L,224,'01    Loudness',35,WHITE,'bold')
    text(L+320,234,'400 ms momentary LUFS',25,MUTED)
    x0,x1=189,R-19
    y0,y1=341,741
    X=lambda t:int(round(x0+(x1-x0)*t/60))
    Y=lambda v:round(y1-(y1-y0)*min(1,max(0,(v+60)/60)))
    legenda=[('power','Power'),('motion','Mechanisms'),('detail','Small sounds'),('scene','PA and view')]
    px=R
    for k,label in reversed(legenda):
        length=round(font('body',24).getlength(label))
        text(px,232,label,24,COL[k],'body','ra')
        px-=length+24
        d.ellipse((px-7,247,px+7,261),fill=COL[k])
        px-=61
    for i,(k,(a,b)) in enumerate(sections.items()):
        u,v=X(a),X(b)
        d.rectangle((u,y0-48,v-2,y0-10),fill=('#254346','#1f353d')[i%2])
        text((u+v)//2,y0-31,k,25,WHITE,'bold','mm')
        d.rectangle((u,y0,v,y1),fill=('#0f242a','#102029')[i%2])
    path=[(X(t),Y(v)) for t,v in zip(tm,lv)]
    d.polygon([(path[0][0],y1)]+path+[(path[-1][0],y1)],fill='#164448')
    for i in range(0,61):
        px=X(i)
        line(px,y1,px,y1+(13 if i%5==0 else 7),MUTED,2)
        if i%5==0:
            line(px,y0,px,y1)
            text(px,y1+21,str(i)+'s',23,MUTED,'mono','ma')
    for db in range(-60,1,10):
        py=Y(db)
        line(x0,py,x1,py)
        text(x0-24,py,str(db).replace('-','−'),23,MUTED,'mono','rm')
    d.line(path,fill=AQUA,width=5,joint='curve')
    # Draw one mark per distinct cue frame, keeping labels off the curve.
    last=[]
    for label,kind,times,ids in groups:
        c=COL[kind]
        left,right=X(times[0]),X(times[-1])
        span=font('bold',22).getlength(label)+12
        mid=max(x0+span//2,min(x1-span//2,(left+right)//2))
        u,v=min(mid-span/2,left-6),max(mid+span/2,right+6)
        row=next((i for i,end in enumerate(last) if end+10<u),len(last))
        if row==len(last):last.append(v)
        else:last[row]=v
        py=y1+75+row*59
        line(min(mid,left),py,max(mid,right),py,c,2)
        for t in times:
            xx=X(t)
            line(xx,py-8,xx,py+5,c,3)
            yy=Y(float(np.interp(t,tm,lv)))
            d.ellipse((xx-5,yy-5,xx+5,yy+5),fill=c,outline=BG,width=1)
        text(mid,py+7,label,22,c,'bold','ma')
    print('Marker rows',len(last),'groups',len(groups))
    end=y1+75+len(last)*59
    assert end<=1180,'Too many overlapping labels'
    line(L,1181,R,1181,w=2)
    text(L,1202,'02    Spectra',35,WHITE,'bold')
    text(L+300,1213,'Frequency in Hz   /   Each panel spans its own section',24,MUTED)
    text(R-755,1215,'Level per bin',24,MUTED,'body','ra')
    text(R-643,1216,'−88',23,MUTED,'mono','ra')
    pic.paste(ink(np.tile(np.linspace(D_MIN,D_MAX,486),(19,1))),(R-622,1225))
    text(R,1216,'−20 dBFS',23,MUTED,'mono','ra')
    for idx,(k,(a,b)) in enumerate(sections.items()):
        px=L+(idx%4)*774
        py=1284+(idx//4)*488
        title,copy=section_note(k,frames)
        dx,dy=px+58,py+66
        width,height=670,241
        text(px,py,k,30,AQUA,'bold')
        text(px+54,py,title,31,WHITE,'bold')
        text(px+728,py+6,secs(a)+' – '+secs(b)+' s',23,MUTED,'mono','ra')
        spec=patch(x[round(48000*a):round(48000*b)],width,height)
        pic.paste(ink(spec),(dx,dy))
        for hz,label in [(10000,'10k'),(2000,'2k'),(500,'500'),(100,'100')]:
            y=dy+round((height-1)*np.log(16000/hz)/np.log(16000/55))
            line(dx-7,y,dx,y,MUTED,1)
            text(dx-12,y,label,19,MUTED,'mono','rm')
        for t in np.arange(np.ceil(a),b):
            xx=dx+round((width-1)*(t-a)/(b-a))
            line(xx,dy+height,xx,dy+height+7,MUTED)
        lines(px+56,py+328,copy,675,size=25,limit=4)
    line(L,2261,R,2261,w=2)
    text(L,2285,'STEREO ANALYSIS',24,GOLD,'bold')
    text(L+310,2285,'Plots use the stereo print. Dots mark picture cues before acoustic delay.',24,MUTED)
    text(R,2290,'SHA-256   '+q['print_sha256'][:16],22,MUTED,'mono','ra')
    return pic

def notes(q,x,frames,sections,groups,tm,lv):
    def rms(a,b):
        clip=x[round(a*48000):round(b*48000)]
        return 10*np.log10(np.mean(clip.astype('f8')**2)+1.e-20)
    md=['# Closing Time  /  Sound map','',
        f"**Stereo print {q['version']}**  ·  48 kHz  ·  24 fps  ·  60 seconds  ·  Cue sheet {q['effects']['source_version']}",
        '',f"Measured from the [printed WAV](../final_mix.wav) at **{q['read_lufs']:.2f} LUFS** integrated. MIX reports **{q['output']['estimated_dbtp']:.2f} dBTP** and up to **{q['master']['max_reduction_db']:.2f} dB** of limiting.",
        '','![Loudness, picture cues and eight section spectrograms](onepage.png)','',
        '## What to listen for','',
        'These notes describe the intended result. Measurements use the printed stereo samples. The momentary range uses complete 400 ms windows inside each section.',
        '','| Section | Time (s) | Intended sound | Momentary LUFS |','|---|---|---|---:|']
    for k,(a,b) in sections.items():
        l=lv[(tm>=a+.2)&(tm<=b-.2)]
        title,copy=section_note(k,frames)
        md.append(f'| {k} · {title} | {secs(a)}–{secs(b)} | {copy} | {l.min():.1f} to {l.max():.1f} |')
    md+=['','## Count the relays','',
         'These values are unweighted stereo RMS in dBFS for the half-second after each picture cue. They include the whole room. The last two food circuits switch together.','',
         '| Sequence | Time (s) | Level (dBFS) |','|---|---:|---:|']
    for name,kind,times,ids in groups:
        if name not in ('Banks','Court','West','Power down'):continue
        for t in times:
            label=' + '.join(k for k in ids if (frames[k]-1)/24==t)
            md.append(f"| {label.replace('_',' ')} | {secs(t)} | {rms(t,t+.5):.2f} |")
    md+=['','## Cue key','',
         'Each dot sits at the picture cue, before travel time through the room. Marks sharing a frame coincide. The pendant is already on at the first frame. The table marker indicates the camera approach. The drop marker, when present, identifies a separate contact.','',
         '| Mark | Time (s) | Picture frame |','|---|---|---|']
    for label,kind,times,ids in groups:
        md.append('| '+label+' | '+', '.join(map(secs,times))+' | '+', '.join(str(round(t*24)+1) for t in times)+' |')
    md+=['','## How to read the page','',
         'The curve shows K-weighted stereo energy with a centred 400 ms window sampled 48 times a second. The first and last points are 0.2 seconds inside the file. A plotted rise can begin before an attack because the window looks ahead.',
         '',
         'Each panel covers its own section from left to right. Short ticks on the lower edge mark full seconds. Frequency rises from 55 Hz to 16 kHz on a logarithmic scale. All eight panels share a fixed colour scale from −88 to −20 dBFS per bin. The analysis uses Hann windows of 8,192 samples below 800 Hz and 2,048 above it. The colour represents the strongest nearby bin after averaging channel powers. No section has its own gain correction.',
         '',
         'The integrated loudness check reads the actual PCM and uses MIX’s K-weighting and gated meter. The true-peak estimate and limiter reduction come from the matching mix report. This page cannot confirm perceived sync, material realism or sound quality by ear.',
         '',f"Print SHA-256  `{q['print_sha256']}`",f"Cue sheet SHA-256  `{q['sources']['events.json']}`",'']
    return '\n'.join(md)
def main():
    test='--test' in sys.argv
    q,x,f,s,wav=fetch(test)
    groups=markers(f,s)
    tm,lv=lcurve(x)
    pic=render(q,x,f,s,groups,tm,lv,test)
    md=notes(q,x,f,s,groups,tm,lv)
    stem=CHECKS/'onepage_test' if test else QC/'onepage'
    tmp=stem.with_suffix('.png.tmp')
    pic.save(tmp,format='PNG')
    pic.resize((W//2,H//2),Image.Resampling.LANCZOS).save(CHECKS/'onepage_review.png')
    mdtmp=stem.with_suffix('.md.tmp')
    mdtmp.write_text(md,encoding='utf8')
    with Image.open(tmp) as img:
        assert img.size==(W,H)
        img.verify()
    assert q['print_sha256']==sha(wav.read_bytes()),'Print changed while measuring. Re-run.'
    tmp.replace(stem.with_suffix('.png'))
    mdtmp.replace(stem.with_suffix('.md'))
    print('Wrote',stem,'for',q['version'],q['print_sha256'][:16],round(q['read_lufs'],3),'LUFS')
if __name__=='__main__':main()

"""World-locked strips of actual consecutive v1c frames, not retimed, tracked in integer preview pixels.
World points behind the camera or outside the viewport are marked by the dark gutter."""
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw
import json,sys,math,numpy as np
import framing
import drive_chain as d
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE=ROOT/'seats/CAMERA/out/v1cframes'
CANDIDATE=ROOT/'master/v1c'
OUT=HERE/'tests/motion'
OUT.mkdir(exist_ok=True)
load=lambda file:json.loads((CANDIDATE/file).read_text(encoding='utf-8-sig'))
ev={r['id']:r for r in load('events.json')['events']}
framing.cam=load('camera.json')['frames']
@lru_cache(maxsize=36)
def frame(f):
    with Image.open(SOURCE/f'f{f:04d}.png') as im:return im.convert('RGB')
def point(k,f):
    if k=='cup':
        x,z,a=d.track(6*d.pitch+.193+d.motion(f))
        return x+.026,-.639,z+.052
    if k=='hand':return (-.441,.078,3.68)
    if k=='dial':return (-.437,0.,3.4)
    if k=='wide':return (.437,0.,3.4)
    if k=='cogs':return (29.5,-.85,.045)
    if k=='spiral':return (13.85,-7.15,1.01)
    if k=='turn':return (21.55,-7.05,.97)
    if k=='sets':return (15.064,7.043,1.411)
    if k=='arcade':return (23.64,6.86,1.27)
    if k=='booth':return (33.2,4.9,1.13)
    if k=='cabinet':return (26.245,10.02,1.25)
    if k=='vinyl':return (12.35,-6.6,.59)
    if k in ev:return ev[k]['pos']
    if isinstance(k,tuple):return k
    raise KeyError(k)
def track(k,f):
    u,v,z=framing.project(f,point(k,f))
    return (float(u),float(v),float(z))
def strip(name,start,k,w,h,n=24,cols=6,scale=1,step=1):
    rows=math.ceil(n/cols)
    image=Image.new('RGB',((w+2)*cols,(h+15)*rows),(8,13,18));draw=ImageDraw.Draw(image)
    inside=[]
    for i in range(n):
        f=start+i*step;src=frame(f);a,b=src.size
        u,v,depth=track(k,f) if type(k)!=list else (*k,1)
        x=round(a*u-w/2);y=round(b*v-h/2)
        cx=i%cols*(w+2);cy=i//cols*(h+15)
        if (x<a and y<b and x+w>0 and y+h>0 and depth>0):
            image.paste(src.crop((x,y,x+w,y+h)),(cx,cy))
        if depth>0 and 0<=u<=1 and 0<=v<=1:inside.append(f)
        draw.text((cx+2,cy+h),str(f),fill=(216,177,121) if f in inside else (135,136,138))
    if scale!=1:image=image.resize((int(image.width*scale),int(image.height*scale)),Image.Resampling.LANCZOS)
    image.save(OUT/(name+'.png'),compress_level=1)
    print(name,'range',start,start+(n-1)*step,'centred in frame',len(inside))
sets=[
 ('fountain',191,'FOUNTAIN_01',125,89,27,9),('fountainb',197,'FOUNTAIN_02',90,95),
 ('fountainc',207,'FOUNTAIN_03',81,69),('air_handler',213,[.28,.24],142,99),
 ('disc',276,'RECORD_DISC',70,68,36,6),('listen',288,'LISTEN',65,65),('sale',432,'FASHION_RIBBON',72,94),
 ('booth_late',679,'BOOTH_FLASH_2',102,92,32,8),('booth_final',695,'BOOTH_FLASH_3',98,86,40,8),
 ('booth_strip',716,'BOOTH_STRIP',93,82),('reverse',665,[.32,.67],118,93,72,9),
 ('hand_a',29,'hand',134,111),('hand_b',44,'hand',134,111),
 ('hand_c',68,'hand',134,111),('hand_d',92,'hand',145,118),
 ('servo',258,'SECURITY',64,53),('cassettes',294,'spiral',87,118,28,7),
 ('record',281,'vinyl',71,68),('turn1',422,'turn',102,110),('turn2',446,'turn',102,110),
 ('TVa',345,'sets',250,152,24,4),('TVb',369,'sets',250,152,28,4),
 ('boot_a',479,'arcade',164,117),('boot_b',503,'arcade',164,117),
 ('boot_rear',486,'cabinet',140,82,40,8),('crane',494,'CLAW',86,102,32,8),
 ('chase',500,'ROCKET',118,108),('rock',510,'ROCKET',128,126,30,6),
 ('fall',517,'ROCKET',131,136,30,6),('cruise',537,'ROCKET',138,122),
 ('comb',584,'cogs',140,106,32,8),('start',593,'cup',126,86),('jam',598,'cup',134,98),
 ('slip',607,'cup',121,89),('running',616,'cup',124,110),('paper',630,'cup',119,98),
 ('rail',676,'ESC_RAIL',91,106),('rise',617,[.5,.48],150,154),('guide',676,[.69,.67],155,136),
 ('pan_wide',745,'wide',64,65,36,9),('time',781,'wide',44,48,72,12),
 ('flash',654,'booth',123,99,44,8),('fan',966,'FAN',124,88,30,6),
 ('room',984,'FAN',121,97,36,6),('plenum',248,'VENT_05',77,58)]
sets.extend([
 ('palm',893,'FROND_05',155,109,48,8),('raft',945,[.43,.16],107,78,24),
 ('chairL',1026,[.50,.54],207,146,24,4),('chairR',1086,[.48,.51],207,146,24,4),
 ('paperbase',1225,'CUP_PAPER',115,95), ('last_hold',1417,[.5,.52],158,115),
 ('stop_music',1365,[.48,.53],168,119,36,6)])
for i in range(1,11):
    key='RING_%02d'%i
    sets.append(('ring'+str(i), ev[key]['frame']-5, key, 121,84))
for i in range(1,6):
    key='VENT_%02d'%i
    sets.append(('vent'+str(i),ev[key]['frame']-3,key,54,46))
def inspect():
    target=set(sys.argv[1:])
    for row in sets:
        if target and row[0] not in target:continue
        if not target and (OUT/(row[0]+'.png')).exists():continue
        try:strip(*row)
        except FileNotFoundError:print('Pending',row[0])
if __name__=='__main__':inspect()

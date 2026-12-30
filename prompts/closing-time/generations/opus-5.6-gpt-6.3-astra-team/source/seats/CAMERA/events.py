"""Build the shared 24 fps cue sheet. Times mapped exactly once here.
Run with CPython in project. Event end is exclusive. Do not add propagation delays here.
"""
from pathlib import Path
import sys, json, os, math
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'common'))
import ct as c

VERSION=1.16
ev=[]
def add(key,start,kind,pos,seat,note,amp=1.0,end=None,bank=None):
    f=c.f(start)
    e=c.f(end) if end is not None else f+1
    d=dict(id=key,frame=f,end=e,type=kind,pos=[round(float(v),5) for v in pos],
           strength=amp,seat=seat,note=note)
    if bank: d['bank']=bank
    assert 0<f<e<=c.F_END+1 and len(pos)==3, d
    ev.append(d)
    return d

def lamp(key,start,kind,pos,seat,note,amp=1.0,bank=None):
    b=bank or c.bank_at(pos[0])
    return add(key,start,kind,pos,seat,note,amp,c.BANKS[b][2],b)

end=c.t(c.F_END+1)
def always(key,kind,pos,seat,note,amp):
    add(key,0,kind,pos,seat,note,amp,end,'ALWAYS')

always('PENDANT','pendant',c.PENDANT,'TABLE','Already burning. Quiet 60 Hz filament.',.21)
for j,p in enumerate(c.EXIT_SIGNS,1):
    always(f'EXIT_{j:02}','exit',p,'SHELL','Red emergency circuit.',.1)
add('CONTACTOR',c.CONTACTOR,'contactor',(c.ESC_X1, c.STORE_Y-.5, 2.4),'LIGHT','Main breaker. Cabinet body, long echo.')
add('CONTACTOR2',c.CONTACTOR2,'contactor',(c.FOOD_X[0]+.3,c.FOOD_OPEN_Y+.6,c.Z1+1.6),'LIGHT','Food court breaker.',.67)
add('CLOCK_SHIVER',c.CONTACTOR,'shiver',c.CLOCK,'MACHINES','Backlash in the train.',.41,c.CONTACTOR+.25)
add('DUST_SLIDE',c.CONTACTOR+.09,'dust',(-c.CLOCK_HALF-.022,.1,c.CLOCK[2]+.28),'MACHINES','Dust trickles down the second hand.',.24,c.TICKS[0]+.16)
for t in range(int(c.TICKS[0]),int(end)):
    add(f'TICK_{t:02}',t,'tick',c.CLOCK,'MACHINES','Spring, tooth, hand settles.' if t<57 else 'Final three ticks, heard from food court.',
        .93 if t in (2,3) else 1.0 if t==4 else .78)
add('THREAD_SNAP',c.TICKS[1],'snap',(-c.CLOCK_HALF-.024,.151,c.CLOCK[2]+.3),'MACHINES','Spider silk under the glass.',.24)
lamp('CLOCK',c.TICKS[2],'bulb',c.CLOCK,'MACHINES','Internal dial lamps.',.71)

# Cues by circuit. Only one coffee wave per unique outage, F2 and F3 trip together.
for b,(x,a,z) in c.BANKS.items():
    pos=(x,0,c.BAR_Z)
    add(b,a,'bank',pos,'LIGHT','Circuit close, ballast strike.',1.0 if b=='ESC' else .85 if not b.startswith('F') else .53,z,b)
    add('OFF_'+b,z,'bank_off',pos,'LIGHT','Circuit dropout, short glass tail.',.53 if b!='F3' else .2,bank=b)
    if b in ('WEST','COURT','B1','B2','B3','B4','B5','ESC'):
        for i,(n,y,h) in enumerate([('BAR',0,c.BAR_Z),('N',(c.STORE_Y+c.VOID_Y)/2,c.SOFFIT-.05),('S',-(c.STORE_Y+c.VOID_Y)/2,c.SOFFIT-.05)]):
            lamp(f'{b}_{n}',a+((i*3+round(x))%5 if i else 0)/c.FPS,'mercury' if b=='COURT' else 'tube',
                 (x,y,h),'SHELL','Centre bar.' if not i else 'North soffit.' if i==1 else 'South soffit.',.56,b)
    else:
        for i,y in enumerate((c.FOOD_Y*.6,-c.FOOD_Y*.6)):
            lamp(b+('_N' if i==0 else '_S'),a+i*.12,'tube',(x,y,c.FOOD_ROOF_Z[0]-.55),'SHELL','Food court lights.',.35,b)
for j,t in enumerate(sorted(set(q[2] for q in c.BANKS.values())),1):
    add(f'RING_{j:02}',t,'ring',(*c.CUP[:2],c.CUP[2]+.083),'TABLE',
        'One fine coffee wave. '+', '.join(k for k,v in c.BANKS.items() if v[2]==t),.24,t+.44)
for j,(dx,dy,t) in enumerate([(-.75,-.51,8.07),(.28,-.93,8.34),(.9,.33,8.74)],1):
    lamp(f'FOUNTAIN_{j:02}',t,'halogen',(c.FOUNTAIN[0]+dx,c.FOUNTAIN[1]+dy,.28),'SHELL','Green underwater lamp.' if j==2 else 'Underwater lamp.',.57,'COURT')
# Ambient sources and transport. Speaker coordinates are wall-clock independent.
speakers=[(c.COURT_C[0],5.15,c.CEIL-.05)]
for i,b in enumerate(('B1','B2','B3','B4','B5','ESC')):
    speakers.append((c.BANKS[b][0],(1 if i%2 else -1)*(c.VOID_Y+.65),c.SOFFIT-.05))
speakers.extend([(c.BANKS[b][0],y,c.FOOD_ROOF_Z[0]-.65) for b,y in [('F1',3.6),('F2',-4.6),('F3',4.7)]])
for i,(key,note) in enumerate([('MUSIC_START','Tape catches.'),('MUSIC_SAG','Tape loses speed.'),('MUSIC_STOP','Transport stops.')]):
    add(key,c.MUSIC[i],'music',speakers[0],'MIX',note,1.0,c.MUSIC[i+1] if i<2 else None)
add('HVAC',c.VENTS_ON,'hvac',(c.BANKS['B3'][0],0,c.CEIL),'MIX','Air handlers wind up.',.55,c.MUSIC[1])
for i,b in enumerate(('COURT','B1','B3','B5','ESC'),1):
    y=(-1 if i%2 else 1)*(c.VOID_Y+.65)
    add(f'VENT_{i:02}',c.VENTS_ON+.32*i,'vent',(c.BANKS[b][0],y,c.SOFFIT-.07),'MACHINES','Loose metal, ribbon flutter.',.3,c.BANKS[b][2],b)
add('SECURITY',10.84,'servo',c.SECURITY_CAM,'MACHINES','Slow surveillance camera servo.',.37,12.23)
for j,(t,pid,dx,dy,amp) in enumerate([(.49,'P1',-.62,.41,.8),(6.32,'P0',.32,.15,.33),(9.18,'P1',-.62,.41,.52),(12.3,'P2',.31,.16,.24),(16.56,'P3',-.7,-.3,.33),(21.54,'P5',-.65,-.1,.43),(29.27,'P6',3.6,.28,.25),(32.47,'P3',-.7,-.3,.39),(37.34,'P1',-.62,.41,.23),(40.68,'P7',.15,.22,.52),(46.56,'P7',.15,.22,.23),(53.18,'P7',.15,.22,.25)],1):
    p=next(q for q in c.PUDDLES if q[0]==pid)
    add(f'DRIP_{j:02}',t,'drip',(p[1]+dx,p[2]+dy,(c.Z1 if pid=='P7' else c.Z0)+.003),'DECAY','Impact '+pid+'. Tail in room.',amp)
add('PALM_RUSTLE',9.68,'rustle',(*c.PALMS[3],2.4),'DECAY','Dry fronds move in draught.',.31,10.58)
add('RECEIPT',12.06,'paper',(12.8,-c.STORE_Y-.32,.94),'SHOPS','Loose paper stirs.',.25,13.48)
add('GRIT',10.51,'grit',(6.35,-1.87,.02),'DECAY','Glass slides off a tile.',.17,10.78)

for store,start in [('RECORD',11.34),('TV',14.31),('FASHION',17.31),('ARCADE',19.86)]:
    _,side,x0,x1=c.STORES[store]; x=(x0+x1)/2
    lamp(store,start,'halogen',(x,side*(c.STORE_Y+1.5),c.SOFFIT-.53),'SHOPS',store+' window lights.',.58)
    for j,d in enumerate((-.87,.0,.91),1):
        lamp(f'{store}_SIGN_{j:02}',start+[.046,.156,.324][j-1],'neon',(x+d,side*(c.STORE_Y-.14),3.48),'SHOPS',store+' fascia segment.',.72)
    lamp(store+'_BLADE',start+.21,'neon',(x0+.47,side*(c.STORE_Y-1),2.75),'SHOPS',store+' blade.',.63)
for layer,lst,h,y in [('LOW',c.STORES,3.52,c.STORE_Y),('UP',c.UPPER_STORES,c.Z1+3.38,c.UPPER_Y)]:
    for i,(k,(_,side,x0,x1)) in enumerate(lst.items()):
        if k in ('RECORD','TV','ARCADE','FASHION','TAILOR','KITCHEN','TOYS'): continue
        x=(x0+x1)/2
        lamp(k,c.BANKS[c.bank_at(x)][1]+.21+.23*(i%3),'sign',(x,side*(y-.1),h),'SHOPS',layer+' background fascia.',.33)
lamp('RECORD_DISC',11.63,'neon',(11.05,-c.STORE_Y-.12,2.38),'SHOPS','Magenta record outline.',.83)
lamp('RECORD_NOTE',11.91,'neon',(11.05,-c.STORE_Y-.11,2.38),'SHOPS','Cyan note.',.75)
lamp('LISTEN',12.12,'led',(12.2,-c.STORE_Y-.33,1.24),'SHOPS','Listening post LEDs turn on.',.24)
lamp('SPINNER',12.36,'motor',(13.44,-c.STORE_Y-.58,1.1),'MACHINES','Cassette spinner spindle, dry bearing squeak.',.57)
for i in range(28):
    row,col=divmod(i,7)
    dt=(col*3+(3-row)*2+((7*i+3*row+1)%5))/c.FPS
    lamp('TV_%02d'%(i+1),14.39+dt,'crt',(13.86+col*.59,c.STORE_Y+.84,.48+row*.5),'MACHINES','CRT degauss, bloom, raster. Bottom row first in ID order.',.81+(.05*(i%4)))
lamp('TURNTABLE',17.71,'motor',(21.7,-c.STORE_Y-.74,.12),'MACHINES','Display platform lurches.',.69)
for j,dt in enumerate((.05,.21,.32,.55,.64,.89),1):
    boot={1:c.t(513),2:c.t(509)}.get(j,20+dt)
    lamp(f'CAB_{j:02}',boot,'cabinet',(22.95+.87*(j-1),c.STORE_Y+1.1,1.32),'MACHINES','Coin-op boot, attract mode.',.55)
lamp('CLAW',20.66,'claw',(28.12,c.STORE_Y+.82,1.51),'MACHINES','Crane relay and lamp.',.57)
lamp('ROCKET',20.91,'bulb',(*c.ROCKET,1.08),'MACHINES','Chaser bulbs.',.71)
lamp('ROCKET_MOTOR',21.28,'motor',(*c.ROCKET,.31),'MACHINES','Gearbox catches and rocks.',.85)
add('ROCKET_DUST',21.63,'dust',(*c.ROCKET,1.2),'MACHINES','Sheet of dust leaves nose.',.36,22.21)

comb=(c.ESC_X0,c.ESC_Y_UP,.1)
for key,start,typ,note,amp,stop in [
    ('START',24.43,'motor','Motor strains. First half-step.',.86,24.93),
    ('LEAVES',24.64,'leaves','Leaves caught under comb.',.64,25.19),
    ('JAM',24.93,'jam','Chain locks. Heavy bang.',1,25.39),
    ('SLIP',25.39,'slip','Belt squeal, pawl releases.',.92,25.77),
    ('RUN',25.77,'run','Chain and comb rhythm, slight limp.',.87,c.BANKS['ESC'][2])]:
    add('ESC_'+key,start,typ,comb,'MACHINES',note,amp,stop,'ESC')
add('ESC_HEAD',25.77,'run',(c.ESC_X1,c.ESC_Y_UP,c.Z1-.23),'MACHINES','Motor gearbox inside head assembly.',.71,c.BANKS['ESC'][2],'ESC')
add('ESC_CUP',26.37,'paper',(32.23,-.629,1.015),'MACHINES','Crushed paper rustles after settling on the running step.',.36,26.81)
add('ESC_RAIL',28.24,'squeak',((c.ESC_X0+c.ESC_X1)/2,c.ESC_Y_UP+.58,c.Z1/2+1),'MACHINES','Rubber at guide roller.',.46,28.86)
palm_start=36.68+.55-10/c.FPS
lamp('PALM',palm_start,'neon',(*c.PALM,c.Z1+1.29),'TABLE','Pink trunk.',.93)
for i,d in enumerate((.21,.38,.49,.66,.87,1.03,1.21,1.49),1):
    lamp(f'FROND_{i:02}',palm_start+d,'neon',(*c.PALM,c.Z1+3.1),'TABLE','Green frond.',.57,'F1')
menus=[(x,c.FOOD_Y) for x in (45.5,53.5,61.5)]+[(c.FOOD_X[1],6),(c.FOOD_X[1],-6)]+[(x,-c.FOOD_Y) for x in (61.5,53.5,45.5)]
for i,(x,y) in enumerate(menus,1):
    lamp(f'MENU_{i:02}',(38.43,38.81,39.39,39.96,40.44,40.93,41.35,41.88)[i-1],'tube',(x,y,c.Z1+2.66),'TABLE','Buzzing menu.' if i==5 else 'Backlit menu.',.79 if i==5 else .54)
lamp('FAN',40.37,'fan',(50.6,3.85,c.Z1+3.9),'MACHINES','Slow fan drags a web.',.58)
add('STEAM',0,'steam',(*c.CUP[:2],c.CUP[2]+.12),'TABLE','Extremely quiet throughout, only audible close up.',.09,end)
add('CUP_PAPER',51.32,'paper',(*c.CUP[:2],c.CUP[2]+.07),'TABLE','Paper flexes at hot seam.',.11,51.64)

# Final component positions supplied by their owners. Placement coordinates give the
# bottom centre. Offset up to the active centre of the screen, motor, or bulb.
placement=json.loads((ROOT/'seats/SHOPS/placement.json').read_text(encoding='utf-8-sig'))
actual=placement['points'].copy()
for ob in placement['placements']+placement['pivots']:
    x,y,z=ob['pos']; k=ob['event']; a=ob.get('asset',k)
    actual[k]=(x,y,z+{'TV':.256,'CAB':1.28,'CLAW':1.45,'RIDE':1.08,'TURNTABLE':.12,'SPINNER':1.1}[a])
actual['FAN']=(56.5,4.2,8.7)
for k,x in [('RECORD',14.95),('TV',18.62),('FASHION',24.02),('ARCADE',28.62)]:
    actual[k+'_BLADE']=(x,c.STORES[k][1]*(c.STORE_Y-1),2.72)
for j,(x,y) in enumerate([(11.5,5.35),(19.5,-5.35),(23.6,5.35)],1):
    actual[f'VENT_{j:02}']=(x,y,c.SOFFIT)
speakers=[(x,sgn*4.1,c.SOFFIT) for x in (11.5,15.5,19.5,23.5,27.5,31.5,37.5) for sgn in (-1,1)]
speakers.extend([(round(c.COURT_C[0]+7.7*math.cos(a),4),round(c.COURT_C[1]+7.7*math.sin(a),4),c.SOFFIT) for a in map(math.radians,(45,135,225,315))])
speakers.extend([(x,s*y,8.6) for x,y in ((c.FOOD_X[0]+.2,8.5),(c.FOOD_X[1]-.1,6)) for s in (-1,1)])
blown=(19.5,-4.1,c.SOFFIT)
holes=[(1.5,-2.5,11.2),(-3.5,1.5,11.6),(47,4,10.5),(55,-5,11.5),(60,6,12.1)]
for k in ['MUSIC_START','MUSIC_SAG','MUSIC_STOP']: actual[k]=speakers[0]
for e in ev:
    if e['id'] not in actual: continue
    e['pos']=[round(float(x),5) for x in actual[e['id']]]
    if e.get('bank') and e['bank']!='ALWAYS':
        b=c.bank_at(e['pos'][0]); e.update(bank=b,end=c.f(c.BANKS[b][2]))
for j in range(4):
    lamp(f'ARCADE_TUNNEL_{j+1:02}',20.2+.1*j,'neon',(25.2,c.STORE_Y+.3+j*.89,2.1),'SHOPS','Arcade portal hoop.',.52)
# Four private flashes down by the escalator. Discharge lasts one frame.
booth=(*c.PHOTOBOOTH,1.47)
add('BOOTH_CHARGE',c.t(658),'charge',booth,'SHOPS','Capacitor ramps up.',.43,c.t(668))
for j,f in enumerate((668,684,699,715),1):
    add(f'BOOTH_FLASH_{j}',c.t(f),'flash',booth,'SHOPS','Blue flash behind curtain, relay pop.',.67)
add('BOOTH_STRIP',c.t(720),'strip',(c.PHOTOBOOTH[0]+.42,c.PHOTOBOOTH[1]-.56,1.08),'SHOPS','Printer feeds strip, drops it into slot.',.55,c.t(734))
# A sound-only cue for the F1 sign's early ballast. The lamp remains keyed to F1.
f1=next(x for x in ev if x['id']=='F1')
add('FOOD_ARROW',c.t(f1['frame']-32),'arrow',(39.45,6.82,7.44),'SHELL',
    'Food court sign starter attempts. Follow F1 early fate hits in master/lamps.json.',.44,c.t(f1['end']),'F1')
# SHOPS' portable player and banner ribbon follow their host circuit. Allow physical
# coast beyond the inclusive beginning and exclusive circuit end in the object's action.
for key,kind,parent,delay,pos,level,note in [
    ('VINYL','vinyl','RECORD',12,(12.35,-6.60,.50),.36,'Portable player. Locked groove at 33 1/3 rpm, then 36 frame coast.'),
    ('FASHION_RIBBON','ribbon','FASHION',20,(18.98,-5.89,1.80),.26,'Banner satin flutter at 2.3 Hz, then 60 frame coast.')]:
    circuit=next(x for x in ev if x['id']==parent)
    add(key,c.t(circuit['frame']+delay),kind,pos,'SHOPS',note,level,c.t(circuit['end']),circuit['bank'])
# Quiet room details measured by FOLEY from TABLE's food.blend.
add('CHAIR_CREAK',c.t(1038),'creak',(49.193,8.792,5.562),'TABLE','Oak chair i32 settling far left.',.2,c.t(1050))
add('TABLE_DRIP',c.t(1098),'drip',(51.031,2.878,5.54),'TABLE','Small drop striking table i20.',.17)
# Directory strikes with the first concourse bank, powers off with the court.
add('DIRECTORY',c.t(158),'sign',(6.62,-3.26,1.26),'SHELL','Directory starter tick. Fully on by f0170.',.32,c.t(1261),'B1')
ev.sort(key=lambda d:(d['frame'],d['id']))
assert len(ev)==len({e['id'] for e in ev})
assert next(e['frame'] for e in ev if e['id']=='ESC')==c.f(4)
assert len([e for e in ev if e['type']=='tick'])==58
doc=dict(version=VERSION,fps=c.FPS,events=ev,speakers=speakers,blown_speaker=blown,roof_holes=holes,
         convention='frame inclusive, end exclusive. pos metres XYZ. strength relative, 0..1. OFF_ events and RING_ are impulses, one ring per distinct shutdown time.')
p=ROOT/'common/events.json'; tmp=p.with_suffix('.tmp')
tmp.write_text(json.dumps(doc,ensure_ascii=True,indent=1)+'\n',encoding='utf8')
os.replace(tmp,p)
print('Published',p,len(ev),'events')

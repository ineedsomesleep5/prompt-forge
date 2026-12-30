"""Original cue. 4/4, 91.5 bpm. All voices are oscillators and filtered noise."""
from audio import *
from functools import lru_cache
from math import pi, sin
import time

BPM=91.5
B=60/BPM
PICKUP=1.5
DUR=(PICKUP+76)*B+3
DIR=SOUND/'music'
# Chords are picked out in position, not stacked root thirds.
# Each tuple is measure number, beat, symbol, left/right keys voicing.
CHANGES=[
(-1,2.5,'Bb13sus','F3 Ab3 C4 Eb4 G4'),
(0,0,'Abmaj9','Eb3 G3 C4 Eb4 Bb4'),
(1,0,'Gm9','D3 F3 Bb3 D4 A4'),
(1,2,'C7(b9)','E3 Bb3 Db4 G4'),
(2,0,'Fm9','C3 Eb3 Ab3 C4 G4'),
(3,0,'Bb13sus','F3 Ab3 C4 Eb4 G4'),
(3,2.5,'Bb13','D3 Ab3 C4 G4'),
(4,0,'Ebmaj9/G','Eb3 Bb3 D4 F4 G4'),
(5,0,'Db13(9)','F3 B3 Eb4 Ab4 Bb4'),
(6,0,'Cm9','Eb3 G3 Bb3 D4 G4'),
(7,0,'Fm11','Eb3 Ab3 Bb3 C4 G4'),
(7,2,'Bb13sus','F3 Ab3 C4 Eb4 G4'),
(7,3,'Bb13','D3 Ab3 C4 G4'),
(8,0,'Eb6/9','G3 Bb3 C4 F4 G4 Bb4'),
(9,0,'Gm7','F3 Bb3 D4 G4'),
(9,2,'C7(b9)','E3 Bb3 Db4 G4 C5'),
(10,0,'Abmaj9','Eb3 G3 C4 Eb4 Bb4'),
(11,0,'Abm6/9','Eb3 Gb3 B3 F4 Bb4'),
(12,0,'Ebmaj9/G','Eb3 Bb3 D4 F4 G4'),
(13,0,'Dm7b5','F3 Ab3 C4 F4'),
(13,2,'G7(b9)','F3 Ab3 B3 D4 G4'),
(14,0,'Cm9','Eb3 G3 Bb3 D4 G4'),
(15,0,'F13','Eb3 A3 C4 D4 G4'),
(16,0,'Fm9','Eb3 Ab3 C4 G4'),
(16,2,'Bb13sus','F3 Ab3 C4 Eb4 G4'),
(17,0,'Abmaj9/Eb','Eb3 Ab3 C4 G4 Bb4'),
(18,0,'Ebadd9','G3 Bb3 Eb4 F4 G4'),
]
# The lead reaches for a high note then folds back down. The spaces are written.
# (offset, pitch, beats, touch)
VIBES={
 -1:[(3,'Bb4',.36,.51),(3.5,'C5',.46,.71)],
 0:[(.04,'Eb5',1.27,.96),(1.5,'D5',.38,.67),(2,'Bb4',.36,.66),(2.55,'C5',1.29,.80)],
 1:[(.5,'G4',.64,.70),(1.53,'Bb4',.37,.62),(2,'Db5',.53,.79),(2.82,'C5',1.09,.60)],
 2:[(.01,'Ab4',1.62,.88),(2,'G4',.39,.58),(2.52,'F4',.74,.74),(3.5,'C5',.46,.68)],
 3:[(0,'Bb4',1.16,.78),(1.49,'G4',.75,.58),(3,'F4',.30,.48),(3.51,'G4',.42,.67)],
 4:[(0,'Bb4',1.25,.86),(1.5,'A4',.41,.67),(2,'F4',.44,.63),(2.55,'G4',1.20,.76)],
 5:[(.26,'Ab4',.60,.69),(1.32,'Bb4',.4,.62),(2,'Eb5',1.51,.91)],
 6:[(0,'D5',.87,.72),(1.02,'C5',.63,.64),(2.48,'G4',1.29,.71)],
 7:[(.05,'Ab4',.69,.54),(1,'G4',.46,.52),(2.48,'F4',.38,.54),(3,'Bb4',.4,.66),(3.49,'C5',.44,.85)],
 8:[(.01,'G5',1.27,1.),(1.5,'F5',.4,.73),(2,'D5',.38,.76),(2.51,'Eb5',1.30,.94)],
 9:[(.51,'Bb4',.68,.74),(1.48,'D5',.34,.6),(2,'Db5',.56,.82),(2.84,'C5',1.60,.74)],
 10:[(.58,'G4',.42,.51),(1.09,'Ab4',.52,.65),(2.47,'Bb4',1.14,.76)],
 11:[(.02,'B4',1.16,.76),(1.53,'Bb4',.37,.62),(2.02,'Gb4',.46,.55),(2.54,'Ab4',.95,.68)],
 12:[(.1,'G4',1.68,.77),(3,'D4',.31,.48),(3.54,'Eb4',.38,.63)],
 13:[(0,'F4',1.0,.72),(1.55,'Ab4',.34,.59),(2,'B4',.41,.67),(2.5,'D5',.84,.78)],
 14:[(.05,'C5',2.0,.85),(2.57,'G4',.36,.59),(3.07,'Bb4',.33,.62),(3.5,'C5',.45,.69)],
 15:[(0,'Eb5',1.30,.86),(1.52,'D5',.4,.67),(2,'A4',.38,.63),(2.52,'C5',1.09,.75)],
 16:[(.47,'Ab4',.77,.62),(1.53,'G4',.35,.54),(2,'F4',1.27,.59)],
 17:[(0,'Eb4',1.46,.71),(2.5,'G4',.45,.57),(3,'Bb4',.38,.63),(3.5,'C5',.38,.69)],
 18:[(0,'Eb5',2.5,.89)]
}
# Bass roots, interior motion, and approach notes change with each phrase.
BASS=[
'Ab1 Eb2 G2 Ab2','G1 D2 C2 E2','F1 C2 Ab1 A1','Bb1 F2 C2 F2',
'G1 D2 Eb2 D2','Db2 Ab1 Bb1 B1','C2 G1 D2 E2','F1 C2 Bb1 D2',
'Eb2 Bb1 C2 F2','G1 D2 C2 G1','Ab1 Eb2 G2 Bb1','Ab1 Eb2 Gb2 Ab1',
'G1 D2 Eb2 C#2','D2 Ab1 G1 B1','C2 G1 Bb1 C2','F1 C2 D2 E2',
'F1 C2 Bb1 D2','Eb2 Eb1 Ab1 Bb1','Eb2 Bb1 Eb2 G2']
def midi(n):
    return 12*(int(n[-1])+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[n[0]]+n.count('#')-n.count('b')
def hz(n):
    return 440*2**((midi(n)-69)/12)
def run():
    tic=time.perf_counter(); rng=np.random.default_rng(761804)
    notes=[]
    def track(): return np.zeros((round(FS*DUR),2),F)
    keys,lead,bass,drums,answer=[track() for _ in range(5)]
    def play(which,bar,beat,pitch,hold,vel,pan=0,lag=0):
        # Variations in attack and release are fixed between renders.
        start=(PICKUP+4*bar+beat)*B+lag+rng.normal(0,.006)
        turn=hold*B*rng.uniform(.965,1.022)
        v=vel*rng.uniform(.942,1.04)
        notes.append([round(start,5),which,pitch,round(turn,4),round(v,4)])
        f=hz(pitch)*2**(rng.normal(0,1.7)/1200)
        def air(t,lo,hi):
            return norm(band(rng.normal(size=len(t)),lo,hi),0.)
        if which=='ep':
            dst=keys
            t=length(turn+.43)
            # Compensate the struck tine for dampers, inharmonic bell & pickup.
            p=TAU*f*(t+.000215*v*(1-np.exp(-46*t)))
            bellp=(1.29*v+.40)*np.exp(-6.65*t)*np.sin(2.006*p+.46*v*np.sin(4.01*p))
            wood=(.37*v+.10)*np.exp(-1.1*t)*np.sin(p)
            body=np.sin(p+bellp+wood)+.27*np.sin(1.00086*p-.4+wood)
            tine=.33*v*np.sin(3.997*p+.24*np.sin(3.97*p))*np.exp(-5.6*t)
            x=(body+tine+.055*v*air(t,1700,6500)*np.exp(-112*t))*np.exp(-t*(.76+.00095*f))
            x+=.009*air(t,170,1400)*np.exp(-67*np.abs(t-turn))
            x*=ramp(t,0,.005)*np.exp(-17*np.maximum(0,t-turn))
            x=np.tanh(x*.87*v)*1.11
        elif which=='vibe':
            dst=lead
            t=length(turn+.9)
            p=TAU*f*(t+.000056*v*(1-np.exp(-76*t)))
            rate=rng.uniform(4.55,4.81)
            wheel=TAU*rate*(t+start)
            vib=np.sin(wheel+.10*np.sin(2*wheel))
            # mallet head, flexural modes of a tuned bar and a soft resonator
            x=(np.sin(p+.06*vib)+.17*np.sin(.99868*p+.27))*np.exp(-1.05*t)
            x+=.24*v*np.sin(p*4.005+.34)*np.exp(-6.8*t)+.115*v*np.sin(p*9.79)*np.exp(-16*t)
            x+=.085*v*air(t,850,6800)*np.exp(-145*t)
            x+=.17*np.sin(p*2-.4)*np.exp(-4.7*t)
            x*=ramp(t,0,.0039)*(.91+.085*vib)*v*np.exp(-8.8*np.maximum(t-turn,0))
        elif which=='bass':
            dst=bass
            t=length(turn+.2)
            p=TAU*f*(t+.00105*(1-np.exp(-42*t))+.00030*np.sin(26*t)*ramp(t,.31,.8))
            x=np.sin(p)+.52*np.sin(2*p+.32)*np.exp(-1.65*t)
            x+=.38*np.sin(p*3.002+.48)*np.exp(-2.9*t)+.24*np.sin(p*4.003)*np.exp(-4.1*t)
            x+=.15*np.sin(p*5.003+.24)*np.exp(-6.2*t)+.069*air(t,560,1900)*np.exp(-69*t)
            x*=v*ramp(t,0,.009)*np.exp(-1.28*t-33*np.maximum(t-turn,0))
            x=np.tanh(1.3*x)
        else:
            dst=answer
            # muted nylon, counter line with independently decaying partials
            t=length(turn+.35)
            p=TAU*f*(t+.00019*(1-np.exp(-53*t)))
            pos=rng.uniform(.17,.235)
            x=sum((np.sin(k*pi*pos)/k)*np.sin(p*(k+.00007*k**3)+.013*k)*
                 np.exp(-(1.78+.4*k)*t) for k in range(1,12))
            x+=.065*air(t,900,4800)*np.exp(-66*t)
            x*=v*ramp(t,0,.003)*np.exp(-20*np.maximum(t-turn,0))
        fade(x,0,.016)
        add(dst,start,x[:,None],np.sqrt([1-pan,1+pan]))
    # hand-rolled chord attacks, occasional key answers up on the off beats
    for i,(m,b,name,chord) in enumerate(CHANGES):
        delta=((CHANGES[i+1][0]-m)*4+CHANGES[i+1][1]-b) if i+1<len(CHANGES) else 4
        pitches=chord.split()
        spread=rng.uniform(.005,.013)
        def strum(at,d,notes,v,lag,sign=1):
            for j,n in enumerate(notes[::sign]):
                play('ep',m,at,n,d-j*spread/B,v*(.88 if j==1 else 1),np.clip((midi(n)-59)*.019-.1,-.3,.27),lag+j*spread)
        strum(b,delta*.90,pitches,.91 if m==8 else .77,-.036 if m>0 else -.008)
        if delta>=3.9 and m in {0,2,4,5,8,10,11,12,14,15,17}:
            offset=[2.48,2.8,3.01,2.34][m%4]
            strum(b+offset,.76,pitches[1:4],.48,.004,-1)
        if m in [3,6,8,11,14] and b==0:
            strum(b+1.47,.43,pitches[2:],.41,.016,-1)
    for m,events in VIBES.items():
        for at,n,d,v in events: play('vibe',m,at,n,d,v,.045,.014)
    play('bass',-1,2.5,'Bb1',1,.68,0,.024)
    play('bass',-1,3.56,'G1',.31,.42)
    for m,chord in enumerate(BASS):
        seq=chord.split(); split=m in (1,7,9,13,16)
        for j,(beat,d,v) in enumerate([(0,1.24,.85),(1.50,.39,.5),(2 if split else 2.53,.79 if split else .86,.67),(3.54,.34,.46)]):
            if j==1 and m in [2,6,11,14,17]:continue
            if j==3 and m in [3,7,12,16]:continue
            play('bass',m,beat,seq[j],d,v,0,.013)
    for m,line in [(0,[(3.48,'Eb4',.5)]),(1,[(0,'F4',.32),(.39,'D4',.55)]),
        (3,[(1.98,'Eb4',.4),(2.47,'D4',.36),(2.84,'C4',.37)]),
        (5,[(.03,'F4',1.),(1.01,'Eb4',.45),(1.56,'B3',.5)]),
        (6,[(1.58,'D4',.37),(2.04,'Eb4',1.)]),
        (7,[(2,'C4',.46),(2.5,'Eb4',.44),(3,'F4',.33),(3.5,'Ab4',.42)]),
        (8,[(.08,'G4',.72),(.96,'C4',.5),(1.53,'F4',.43),(2.51,'Eb4',1.38),(3.36,'G4',.31)]),
        (9,[(.45,'F4',.58),(1.14,'G4',.52),(2.49,'E4',.68)]),
        (11,[(1,'F4',.39),(1.55,'Eb4',.55)]),(12,[(2.05,'Bb3',.47),(2.53,'D4',.55)]),
        (14,[(1.08,'D4',.45),(1.47,'Eb4',.58)]),(16,[(3.07,'Eb4',.45),(3.48,'C4',.53)])]:
        for at,n,d in line:play('nylon',m,at,n,d,.64 if m!=8 else .87,.25,.025)

    # Drum machine, with slightly late backbeat, soft shuffled hats and brush sweeps
    def hit(m,beat,sound,v,pan=0,late=0):
        at=(PICKUP+4*m+beat)*B+late+rng.normal(0,.005)
        v=v*rng.uniform(.91,1.06)
        t=length(dict(k=.42,s=.35,h=.18,o=.39,r=.15,b=.43,c=1.72)[sound])
        n=rng.normal(size=len(t))
        def sinp(f): return np.sin(TAU*f*t)
        if sound=='k':
            ph=TAU*(58*t+1.94*(1-np.exp(-48*t)))
            x=np.tanh(.93*np.sin(ph)+.38*np.sin(2*ph)+.21*np.sin(3*ph))
            x+=.09*norm(band(n,430,2800),0)*np.exp(-170*t)
            x*=np.exp(-15*t)
        elif sound=='s':
            skin=(sinp(187)+.4*sinp(312)+.24*sinp(451))*np.exp(-32*t)
            sn=band(n,650,6100)+.32*band(n,4000,10600)
            x=.39*skin+.78*sn*np.exp(-20*t)+.56*band(n,320,1480)*np.exp(-14*t)
        elif sound=='r':
            x=(sinp(426)+.89*sinp(823)+.38*sinp(1903)+.7*n)*np.exp(-59*t)
        elif sound in ('h','o','c'):
            clang=sum(sinp(f*rng.uniform(.98,1.02)) for f in [3009,5051,6454,7309,9511])
            x=(band(n,3260,12100)+.04*clang)*np.exp(-dict(h=41,o=15,c=4)[sound]*t)
        else:
            x=band(n,960,6800)*np.sin(pi*t/t[-1])**2*(.65+.35*np.cos(26*t))
        fade(x,.0017 if sound!='s' else .003,.019)
        add(drums,at,x[:,None],v*np.sqrt([1-pan,1+pan]))
    for m in range(-1,19):
        if m>=0:
            hit(m,0,'k',1)
            if m%4 in [1,2]: hit(m,1.55,'k',.52)
            if m%4!=3: hit(m,2.01,'k',.74)
            if m%4 in (0,3): hit(m,2.53,'k',.58)
            if m in (5,7,11,15,17):hit(m,3.53,'k',.49)
            hit(m,1,'s',.75,-.055,.027)
            if m%3!=2: hit(m,1,'r',.24,-.18,.023)
            if m%2:hit(m,2.82,'s',.16,-.055,.017)
            hit(m,3,'s',.83,-.055,.022)
            if m in [3,7,15]:hit(m,3.49,'r',.22,.22,.019)
            if m in [0,5,8,14]: hit(m,0,'c',.115,.39,.018)
        for j in range(8):
            if m==-1 and j<5:continue
            if j==6 and m in [2,8,13,16]: continue
            beat=j*.5+(.043 if j%2 else 0)
            hit(m,beat,'o' if j==7 and m in (1,3,7,9,11,14,17) else 'h',
                [.18,.125,.147,.137,.20,.14,.13,.12][j],.24,-.006)
        hit(m,3.37,'b',.078,-.38)
        if m%2==0: hit(m,1.27,'b',.079,-.42)
    # Period modulated piano send and springy short stereo room printed to the master.
    idx=np.arange(len(keys))
    t=idx/FS
    for k in (0,1):
        phase=k*pi*.91
        keys[:,k]+=.28*np.interp(idx-FS*(.016+.0023*np.sin(TAU*.61*t+phase)),idx,keys[:,k])
        keys[:,k]*=.91+.083*np.sin(TAU*4.17*t+phase*.6)
    tracks={'piano':norm(filt(keys,103,'highpass'),-22.1),'vibes':norm(lead,-23.3),
            'nylon':norm(answer,-31.8),'bass':norm(bass,-22.4),'brushes':norm(drums,-26.)}
    source=tracks['piano']*.54+tracks['vibes']+tracks['nylon']*.73+.40*tracks['brushes']
    verb=track()
    for k in (0,1):
        rt=length(1.15)
        ir=band(rng.normal(size=len(rt)),210,5700)*ramp(rt,.017,.049)*np.exp(-7.5*rt)
        ir/=np.linalg.norm(ir)
        verb[:,k]=signal.oaconvolve(source[:,k],ir.astype(F))[:len(source)]
        add(verb[:,k],B*(.75 if k==0 else .5),tracks['vibes'][:,k],.43)
    tracks['plate']=norm(verb,-36.6)
    clean=sum(tracks.values())
    gain=amp(-2.4)/np.abs(clean).max()
    records=[]
    for n,x in [*tracks.items(),('clean',clean)]:
        dest=DIR/(n+'.wav')
        y=fade(x*gain,.012,.28)
        print(n,'peak %.2f, rms %.2f'%(db(np.max(np.abs(y))),db(rms(y))))
        wav(dest,y)
        records.append((dest,'score.py',f'original 91.5 bpm music / {n}'))
    ledger(records)
    writejson(DIR/'score.json',dict(tempo=BPM,beats_per_bar=4,pickup_beats=PICKUP,chords=CHANGES,notes=sorted(notes)))
    print('rendered %d notes in %.1fs'%(len(notes),time.perf_counter()-tic))
if __name__=='__main__': run()

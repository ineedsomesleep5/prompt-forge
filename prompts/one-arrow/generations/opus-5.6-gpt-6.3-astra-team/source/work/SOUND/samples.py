"""Quick audition of pitch and bandwidth on selected recorded textures."""
import sys
sys.path.insert(0,"sound")
sys.dont_write_bytecode=True
from edit import *
rows=[
 ("bow",.505,1.125,.53,40,460),
 ("bow",.505,1.02,.867,60,870),
 ("mitt",.230,.527,.28,45,373),
 ("iron",.001,.339,.40,40,276),
 ("wood",12.254,12.48,.205,49,630),
 ("step",.195,.61,.53,62,580),
 ("blade",.000,.17,.257,87,2700),
 ("longbow",.072,.372,.275,43,496),
 ("hide",6.43,6.67,.98,196,4900),
 ("nock",.34,.51,.78,165,3800),
 ("crust",.12,.255,.73,455,5700),
 ("ice",1.774,1.83,.94,1300,6500),
 ("bamboo",5.317,5.578,.32,85,2510)
]
pieces=[]
for k,a,b,v,l,h in rows:
    y=filterband(cut(k,a,b,v),l,h)
    trim(y,.0008,min(.1,.25*len(y)/RATE))
    y*=.8/peak(y)
    pieces.extend([y,np.zeros(secs(.26))])
    sp=abs(np.fft.rfft(y))
    print(k,"peak frequency",round(sp.argmax()*RATE/len(y)), "attack ms",round(1000*np.argmax(abs(y)>.2)/RATE,2))
sf.write(ROOT/"work/SOUND/samples.wav",np.hstack(pieces),RATE,subtype="PCM_24")

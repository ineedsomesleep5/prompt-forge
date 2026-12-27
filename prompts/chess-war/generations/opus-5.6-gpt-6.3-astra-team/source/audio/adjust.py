from pathlib import Path
import json
p=Path('audio/cues_v1.json');c=json.loads(p.read_text())
c['extra_frames'].update(ice_return=['lake',17])
c['anchors']['ice_return']=654/30
c['dips']=[d for d in c['dips'] if d[0] in ['ring','still']]
c['holes']=[['e4',-.43,-.017],['contact',-.45,-.016],['stamp',-.401,-.016],['burst',-.448,-.016],['gold',-11/30,-.017]]
for a,start,end in c['holes']:c['dips'].append([a,start,a,end,.017,.016,[]])
c['dips'].append(['hush',0,'grind',0,0,.009,['thread']])
c['dips'].append(['home',-.061,'sun',-.017,.02,.039,['rewind']])
for a,dt,b in [('shatter',.32,'wave'),('stamp',.274,'ice_return'),('burst',.42,'rebuild'),('gold',.52,'galaxy')]:
 c['dips'].append([a,dt,b,-.018,.048,.045,['light','sub','fragments']])
c['dips'].append(['still',.49,'fall',0,.18,.014,[]])
c['dips'].append(['fall',0,'impact',-.064,.31,.041,[]])
E=[x for x in c['events'] if x[2]!='drums' and x[0]!='home']
c['events']=E
for z in E:
 a,t,m,k,o,d,g,s,pan,q,h,l,i,f,r=z
 if a=='crack':z[6]-=5
 if a in ['shatter','burst','gold','stamp'] and k in ('kettle','drum'):z[5]=.29 if a!='stamp' else .15;z[13]=.095
 if a=='lake' and k=='frost':z[2]='fragments';z[6]-=8
 if a=='shatter' and k=='breakage' and t>0:z[2]='fragments';z[6]-=3
 if a=='gold' and k=='horn' and t>.1:z[2]='fragments';z[6]-=8
 if a=='hang' and k=='bell':z[6]-=3
 if a=='gold' and k=='gear':z[6]-=4
 if a=='reverse' and k=='chess':z[5]=.21
 if a=='hooves':z[2]='fragments';z[6]-=23
def e(a,k,o,d,g,s=1,t=0,p=0,q=0,h=60,l=14000,i=.002,f=.08,r=.12,m='foley'):
 E.append([a,round(t,6),m,k,o,d,g,s,p,q,h,l,i,f,r])
e('hush','glass',.253,.47,-52,.64,0,0,0,900,2700,.022,.22,0,'thread')
for a,d in [('shatter',2.2),('stamp',.94),('burst',1.93),('gold',1.53)]:
 e(a,'rock',3.1,d,-33,.67,.09,0,0,33,103,.16,.48,0,'sub')
for a,t,g,stretch in [('lift',.04,-27,1.24),('ranks',0,-26,1.14),('wave',0,-25,1),('leap',0,-24.5,1.08),('ice_return',0,-24,.88),('inside',0,-23,1),('rebuild',0,-22,.92),('grind',.01,-21,1),('roads',0,-20,1.15),('galaxy',0,-19,.91),('king',.07,-18.5,1),('home',0,-20,.65)]:
 for j,(dt,v) in enumerate([(0,0),(.28,-4),(.42,-6),(.7,-1),(.98,-2)]):
  off=t+dt*stretch
  if a=='home':
   e(a,'chess',[26.26,21.65,35.2,33.7,26.26][j],.18,g+v,-[.7,.82,.94,.63,.75][j],off-.135,0,0,95,6800,.064,.008,0,'rewind')
   e(a,'hit',.412,.174,g+v,-.72,off-.124,0,0,52,1150,.065,.018,0,'rewind')
  else:
   e(a,'kettle',0,.49,g+v,[.84,1.2,1.22,.94,.84][j],off,0,0,65,4600,.001,.24,.08,'drums')
   e(a,'tom',.088,.22,g+v-6,.49+j*.044,off-.015,(-1)**j*.3,0,155,7200,.002,.11,.06,'drums')
   if j in [0,3,4]:e(a,'drum',0,.67,g+v-1,.82,off+.009,0,0,35,1500,.001,.33,.08,'drums')
c['ride']=[['board',0,0],['hook',0,1],['fly',0,-1],['e4',0,0],['e5',0,-2],['dive',0,-5],['pawn',0,-6],['ranks',0,-1],['hop4',0,0],['shatter',0,-1],['shatter',.48,-5],['wave',-.08,-4],['wave',0,0],['field',0,-2],['knight',0,-6],['rear',0,-5],['leap',0,0],['avalanche',0,1],['cliff',0,-2],['stamp',0,0],['ice_return',0,-1],['rook',0,0],['inside',0,0],['burst',0,0],['hang',.32,-5],['rebuild',-.11,-4],['rebuild',0,-1],['bishop',0,-7],['cut',0,-7],['razor',0,-1],['glass_slam',0,-3],['grind',0,-1],['floor',0,-1.9],['queen',0,-4],['roads',0,-2],['ring',0,0],['crown',0,-4],['gold',0,1],['gold',.62,-3],['galaxy',-.11,-3],['galaxy',0,.4],['king',0,-1],['mate',0,-2],['still',0,-3],['fall',0,-8],['impact',-.15,-6],['impact',0,1],['detonate',.28,-1.6],['reverse',0,-2],['home',0,0],['sun',0,-3]]
c['focus']=[['e4',.26,-16],['stamp',.15,-14.9],['impact',.26,-13.9],['burst',.29,-12.9],['gold',.4,-11.65]]
c['ride'] += [['dive',.48,-9],['pawn',.93,-9],['field',.37,-8],['knight',.84,-9],['window',.52,-10],['beam',0,-11],['cut',.58,-9],['shard',.19,-8],['queen',.66,-9],['fall',1.41,-11],['reverse',.43,-6]]
c['focus']=[['e4',.335,-16],['stamp',.26,-14.4],['impact',.38,-14.6],['burst',.4,-11.8],['gold',.44,-10.8]]
c['shape']={'gold':-11.85,'burst':-12.38,'impact':-12.94,'stamp':-13.62,'e4':-14.28,'e5':-16,'mate':-15.83,'shatter':-16.5,'floor':-16.1,'hop5':-16.5,'rebuild':-16.8,'turn':-16,'hook':-15.8,'roads':-17,'giants':-16.4,'army':-17,'ranks':-17}
e('stamp','frost',11.005,.28,-20,.77,.028,h=175,f=.089,m='rupture')
e('burst','slab',5.92,.43,-21,1.05,.036,h=75,f=.17,m='rupture')
e('gold','gear',.27,.48,-23,.68,.008,h=280,f=.22,m='light')
c['ride'] += [['knight',.03,-11],['rear',.31,-8],['dive',.05,-10],['pawn',1.24,-10],['shard',.42,-12],['queen',1.14,-10],['bishop',.28,-12],['burst',.58,-9],['shatter',.52,-9],['wave',-.24,-8],['rook',.67,-3],['inside',-.15,-3.5],['inside',.86,-2.7],['reverse',.66,-7],['sun',.35,-7]]
c['shape'].update(impact=-12.89,stamp=-13.72,razor=-16.8)
for z in E:
 if z[0]=='stamp' and z[3]=='frost' and z[1]>0:z[1]=.098
 if z[0]=='stamp' and z[3]=='thunder':z[1]=.078
 if z[0]=='still':z[6]-=2
 if z[0]=='crack':z[6]+=5
 if z[0]=='hush':z[6]+=6
 if z[0]=='home' and z[2]=='rewind' and z[1]<0:z[1]+=.045
c['dips'][-3]=['still',.49,'fall',0,.2,.014,[]] if c['dips'][-3][0]=='still' else c['dips'][-3]
c['ride'] += [['e5',.45,-8],['ranks',-.13,-9],['field',-.3,-7],['leap',-.2,-9],['rebuild',.49,-8],['beam',-.44,-12],['razor',-.13,-9],['floor',.49,-7],['roads',-.12,-10],['ring',-.75,1.6],['mate',.46,-5],['home',-.23,-8],['sun',.64,-7]]
c['shape'].update(home=-21.7)
def write(c):
 E=c.pop('events')
 Path('audio/trial.json').write_text(json.dumps(c,indent=2)[:-2]+',\n  "events": [\n    '+',\n    '.join(map(json.dumps,E))+'\n  ]\n}\n')
write(c)


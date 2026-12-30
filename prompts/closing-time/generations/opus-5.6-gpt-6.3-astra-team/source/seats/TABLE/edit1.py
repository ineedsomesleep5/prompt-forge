import re
def sub(p,L):
    s=open(p,encoding='utf8').read()
    for a,b in L:
        n=s.count(a); assert n,(p,a[:60]); s=s.replace(a,b)
    open(p,'w',encoding='utf8',newline='\n').write(s); print(p,'ok')
D='(.335,.300,.255,1)'; N='(.290,.276,.250,1)'; d1,d2='(.235,.212,.182,1),(.400,.368,.322,1)','(.215,.205,.187,1),(.372,.356,.325,1)'
sub('furn.py',[(D,N),(d1,d2),('(.14,.122,.104,1)','(.125,.117,.105,1)'),("d=(d.ss(.12,.72)*amount).clip()","d=(d.ss(.12,.72)*amount).max((n*.22+f*.10-.02)*amount).clip()"),
 ("'oak':('9A6B3F','B98C5C')","'oak':('6B4229','8E6142')"),("lin('7A5434'),lin('A5825A')","lin('6B4229'),lin('8E6142')"),("lin('8E7250'),lin('B09A76')","lin('7C5A3E'),lin('9C7C5C')"),("lin('6E5436')","lin('5A3E2A')"),("lin('9C8058'),lin('6A4F33')","lin('8A6A4A'),lin('583D28')")])
sub('counters.py',[(D,N),("lin('CFC4AE')","lin('CFCBC0')"),("lin('E4D9C2')","lin('E2DDD0')"),("lin('6A5640')","lin('6B6358')"),("lin('5B5146')","lin('56524C')"),("lin('8E7D66')","lin('8A8376')"),("lin('3B3026')","lin('38332E')"),("'D6C7A6','B9A57E'","'D4CCBA','B5A98F'"),("'DDD6C6','BFB292'","'DEDACE','BDB5A2'"),("'8A5B32','A97F50'","'6E4228','875838'"),("'DAD0B6','C4B48E'","'D9D4C6','C2B9A4'"),("'8E7D66'","'857C70'"),("'E0D6C2'","'DEDACE'"),("'DDCDB4'","'DCD7CA'"),
 ("film*1.25)","film*.70)"),("ct.tag_lamp(o,ev,'sign',.3); o['ct_fate']='flutter' if k in (4,1) else 'dead'","ct.tag_lamp(o,ev,'sign',.6); o['ct_fate']='flutter' if k in (1,4,6) else 'dead'")])
sub('build_food.py',[(d1,d2),("chair((hx+.085,hy+.545,Z),-np.pi/2+.19,False,which=0); chair((hx-.07,hy-.475,Z),np.pi/2-.07,False,which=5)","chair((hx+.02,hy+.70,Z),-np.pi/2-.62,False,which=4); chair((hx-.13,hy-.405,Z),np.pi/2+.11,False,which=5)      # one shoved back at an angle, one pushed right in"),("exec(open(HERE+'/counters.py',encoding='utf8').read())","exec(open(HERE+'/counters.py',encoding='utf8').read()); exec(open(HERE+'/rafts.py',encoding='utf8').read())")])
sub('herolib.py',[(D,N),
 ("rim=(m.xyz()[0]*m.xyz()[0]+m.xyz()[1]*m.xyz()[1]).sqrt().ss(.12,.52); dust=m.mix(rim*.55,dust,(.56,.60,.66,1),'MULTIPLY')","rim=(m.xyz()[0]*m.xyz()[0]+m.xyz()[1]*m.xyz()[1]).sqrt().ss(.07,.47); pat=m.noise(4.2,4,.6).ss(.32,.68); dust=m.mix(1.0,dust,m.mix(pat,(.50,.505,.515,1),(.74,.735,.72,1)),'MULTIPLY'); dust=m.mix(rim*.80,dust,(.40,.44,.50,1),'MULTIPLY')")])
sub('steam.py',[("K=dict(gain=.055,disc=.035,bright=.105)","K=dict(gain=.050,disc=.014,bright=.125,base=.075,sharp=.30)"),
 ("d=q*q*J['code']; a=1-(d*-gain).exp()","d=q*q*J['code']; d=d*(d/11+.02).max(.0001)**K['sharp']; a=1-(d*-gain).exp(); a=a*(uv[1].ss(.0,K['base'])*(1-uv[1].ss(.55,1.0)*.45) if len(parts)==2 else 1.0)"),
 ("power.kelvin(2700); k=k/k.max(); c=tuple(.62*k+.38)+(1,)","power.kelvin(3600); k=k/k.max(); c=tuple(.70*k+.30)+(1,)")])

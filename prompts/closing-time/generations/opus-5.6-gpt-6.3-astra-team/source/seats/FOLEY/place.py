"""One dry placement per sound or layer. CAMERA owns every start and stop.
External use: call python seats/FOLEY/place.py after any change to event positions,
or python seats/FOLEY/build.py after a timing or lamp change.
"""
from electrical import *
from collections import Counter
import json
def index(events,lamp_report=None,dry_names=None):
    kinds=Counter()
    reportpath=BASE/'checks'/'lamp_hits.json'
    hits=lamp_report if lamp_report is not None else (json.loads(reportpath.read_text()) if reportpath.exists() else {})
    if dry_names is None:dry_names={p.name for p in LIB.glob('*.wav')}
    rows=[]
    def add(file,gain,desc='',loop=False,tail=False,role=None):
        path=LIB/(file+'.wav')
        if path.name not in dry_names:raise FileNotFoundError(path)
        if loop and hits.get(k,{}).get('dead'):return
        if hits.get(k,{}).get('dead'):gain-=9
        end=e['end'] if (loop or tail) else None
        rows.append(dict(id=k,file='dry/'+path.name,frame=e['frame'],pos=e['pos'],gain_db=round(float(gain),2),notes=desc or e['note'],loop=loop,end_frame=end,role=role or typ))
    def bed(name,i,count,gain,desc=''):
        add(f'{name}_bed_{i%count:02d}',gain,desc or name+' | continuous until power loss',True,role='bed')
    def hit(name,i,count,gain,desc=''):
        add(f'{name}_{i%count:02d}',gain,desc)
    def lightfile(fallback):
        generated=LIB/('lamp_'+k.lower()+'.wav')
        return generated.stem if generated.name in dry_names else fallback
    for e in events:
        typ,k=e['type'],e['id']
        # The late directory patch has one take of its own and must never
        # advance the sign-bed variant counter for the locked storefronts.
        i=kinds[typ]
        if k!='DIRECTORY':kinds[typ]+=1
        r=seed(k)
        strength=e.get('strength',1)
        jig=r.uniform(-.7,.7)
        if typ=='music':continue
        if typ=='tick':
            g=(0,-.3,-1.)[i] if i<3 else (-1 if i>=sum(x['type']=='tick' for x in events)-3 else -min(18,4+i*1.1))
            ending=i==sum(x['type']=='tick' for x in events)-1
            note='Single damped latch. No return contact.' if ending else 'Stamped hand, ratchet and pawl at +2 frames. '+e['note']
            add('clock_%02d'%i,g,note)
        elif typ=='shiver':add('clock_flex',-16.5)
        elif typ=='dust':add('mica_dust' if k=='DUST_SLIDE' else 'rocket_dust',-26 if k=='DUST_SLIDE' else -10)
        elif typ=='snap':add('silk_release',-22)
        elif typ=='contactor':hit('contactor',i,2,9 if i==0 else 2)
        elif typ=='bank':
            gain=[12,8,7.4,6.5,6,5.5,3.4,4.8,-3,-3.5,-5][min(i,10)]
            hit('bank_on',i,20,gain,'Breaker body, primary relay, conduit and fluorescent bus.')
        elif typ=='bank_off':
            hit('bank_off',i,14,([5,4.8,4.6,4.3,4,3.8,3.3,2.1,-2.5,-8,-17][min(i,10)]),'Cabinet drops out. Split food circuits share one ripple.')
        elif typ=='tube':
            menu=k.startswith('MENU_'); bad='buzz' in e['note'].lower()
            add(lightfile('starter_%02d'%(i%14)),(-1 if menu else -11)+jig, 'Warm-up impulses. '+e['note'])
            if bad:bed('bad_choke',0,2,-7)
            elif menu or k.endswith('_BAR'):bed('ballast',i,11,(-22 if menu else -20)+jig)
            else:bed('ballast',i,11,-28+jig)
        elif k=='DIRECTORY':
            d=hits.get(k,{})
            if len(d.get('hits',()))!=3 or d['hits'][0]!=e['frame']:
                raise RuntimeError('Refresh the B directory sign from the matching light report first.')
            add('lamp_directory',-5.5,'Small starter tick through the directory diffuser. Two softer retries.')
        elif typ=='sign':
            add(lightfile('starter_%02d'%((i+5)%14)),-13+jig)
            bed('ballast',i+3,11,-30+jig)
        elif typ=='arrow':
            if (hits.get(k,{}).get('hits') or [None])[0]!=e['frame']:
                raise RuntimeError('Refresh early sign from the matching master bake first.')
            add('lamp_food_arrow',-5.5,'Early FOOD COURT attempts, followed by a steady hold.')
        elif typ=='neon':
            g=-3.2 if k=='PALM' else -6 if k.startswith('FROND') else -4.9
            add(lightfile('neon_arc_%02d'%(i%14)),g+jig,'Segment breakdown and arc. '+e['note'])
            bed('neon',i,6,(-17.5 if k=='PALM' else -23.5)+jig)
        elif typ=='mercury':
            hit('mercury_ignite',i,2,-8+jig)
            bed('mercury',i,2,-23+jig)
        elif typ in ('halogen','sign','led','hvac'):
            hit('relay',i+4,14,(-13 if typ=='led' else -2 if typ=='hvac' else -5)+jig)
        elif typ=='bulb':
            if k=='ROCKET':add('chaser',-13,'Three-frame relay chase.',tail=True)
            else:hit('relay',i,14,-16)
        elif typ=='exit':bed('ballast',i,11,-38)
        elif typ=='pendant':
            bed('pendant',0,1,-29)
            bed('filament',0,1,-29,'Close filament sizzle, independently controllable.')
        elif typ=='vinyl':add('vinyl_track',-3,'One needle catch per 360-degree platter turn. Includes coast.')
        elif typ=='ribbon':add('fashion_ribbon',-3,'Three satin strips. Includes deceleration at power loss.')
        elif k=='CHAIR_CREAK' or typ=='creak':add('oak_settle',-6,'A distant oak chair takes its weight once.')
        elif k in ('TABLE_DRIP','DRIP_TABLE','TABLE_DROP'):add('table_drop',-12,'One bead hitting dry laminate.')
        elif typ=='chair':add('chair_pass_'+k[-1].lower(),-9.5,'Lens slips past still tube and foot cap.')
        elif typ=='steam':bed('steam',0,1,-31)
        elif typ=='ring':hit('coffee',i,10,-25.6+jig)
        elif typ=='drip':hit('drip',int(k[-2:])-1 if k.startswith('DRIP_') and k[-2:].isdigit() else i,16,-4+jig+10*np.log10(strength/.8))
        elif typ=='vent':bed('vent',i,5,-18.7+jig,'Flapping ribbon, intermittent vent clinks.')
        elif typ=='rustle':add('fronds',-7)
        elif typ=='grit':add('glass',-9.5)
        elif typ=='servo':add('security',-9,tail=True)
        elif typ=='paper':
            file,g={'RECEIPT':('receipt',-10),'ESC_CUP':('crushed_cup',-10.5),'CUP_PAPER':('cup_seam',-23.7)}[k]
            add(file,g,tail=True)
        elif typ=='motor':
            file,g={'SPINNER':('spinner',1.4),'TURNTABLE':('turntable',.7),'ROCKET_MOTOR':('rocket_motor',.8),'ESC_START':('esc_start',1.3)}[k]
            add(file,g,tail=k!='ESC_START')
            if k=='ROCKET_MOTOR':add('rocket_tune',-8.5,'Worn piezo with a skipped note.',role='ride')
        elif typ=='crt':
            n=int(k.rsplit('_',1)[1])
            hit('crt',n-1,28,-11.5+jig+10*np.log10(strength/.90),'PTC wobble, relay and electrostatic ticks.')
            if n in (3,6,9,14,17,23,26):add('snow_%02d'%(n%5),-23+jig,'Persistent snow per MACHINES.',True,role='bed')
            elif n%6==1:bed('television',i,3,-29+jig)
        elif typ=='cabinet':hit('arcade',int(k.split('_')[-1])-1,6,-2+jig)
        elif typ=='claw':add('claw',-2.2)
        elif typ=='leaves':add('leaves',-3.6,tail=True)
        elif typ=='jam':add('esc_jam',3.4)
        elif typ=='slip':add('esc_slip',-2.2)
        elif typ=='run':
            if k=='ESC_HEAD':add('esc_head',-10.2,'Upper drive motor. Ramp and gear mesh.',tail=True)
            else:add('esc_run',-3.2,'Lower comb. 0.40 m treads, first crest at +16 frames.',tail=True)
        elif typ=='squeak':add('esc_rail',-7.2,tail=True)
        elif typ=='charge':add('booth_charge',-5,tail=True)
        elif typ=='flash':hit('booth_flash',i,4,2.3+jig)
        elif typ=='strip':add('booth_strip',2.9,tail=True)
        elif typ=='fan':add('fan',-3.3,tail=True)
        else:raise ValueError((typ,k))
    return rows
def main():
    doc=ct.load('events.json')
    assert doc['fps']==ct.FPS
    events=sorted(doc['events'],key=lambda e:e['frame'])
    rows=index(events)
    ids={e['id'] for e in events if e['type']!='music'}
    assert ids=={p['id'] for p in rows}
    jsonfile=SOUND/'foley.json'
    tmp=jsonfile.with_suffix('.tmp')
    tmp.write_text(json.dumps(dict(sr=SR,source_version=doc['version'],events=rows),indent=1)+'\n',encoding='utf8')
    tmp.replace(jsonfile)
    print('Placed',len(rows),'sources from',len(ids),'of',len(events),'events (music to MIX), version',doc['version'])
if __name__=='__main__':main()

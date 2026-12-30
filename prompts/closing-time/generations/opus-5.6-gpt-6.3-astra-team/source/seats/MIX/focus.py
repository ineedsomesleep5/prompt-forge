"""Small performance adjustments prompted by the full-size lighting checks.

Apply to the dry voice and/or routing before spatial processing, never to the
finished stereo media. Distances, relay times and tape speed remain unchanged.
"""
from space import *

def foreground(s,r,x,config):
    name=r['id']
    event=lambda k:ct.t(s.events[k]['frame'])
    def field(center,lo,hi,level,attack,release):
        origin=event(center)
        return ride([(origin+lo-attack,0.),(origin+lo,level),
                    (origin+hi,level),(origin+hi+release,0.)])
    if name in ('MENU_07','MENU_08') and r['role']!='bed':
        config['level']-=4.
    if name=='FAN':
        config['level']+=field('MENU_07',-.13,.93,2.,.32,.46)
    if name=='DRIP_11':
        # The stone splash is several metres away. Keep its previous room
        # energy. The nearby droplet on the table now stays distinct.
        config['level']-=6.
        config['room']*=amp(6.)
    if name=='ROCKET_DUST' or r['role']=='ride' and name=='ROCKET_MOTOR':
        config['level']+=field('ROCKET_DUST',.0,.21,-3.,.068,.087)
    if name=='FASHION_RIBBON':
        x=bell(x,3490,.59,-4.5)
    if name.startswith('TV_') and r['file'].startswith('dry/snow_'):
        last=max(ct.t(e['frame']) for e in s.events.values() if e['type']=='crt')
        config['level']+=ride([(last-.03,0.),(last+.166,2.),(last+.93,2.),(last+1.18,0.)])
    if name=='ESC_CUP':
        x=bell(x,3500,.54,-3.45)
    if name=='ESC_RAIL':
        config['level']+=field('BOOTH_FLASH_2',-.025,.12,-2.,.073,.083)
    return x,config

"""Close food-court details. All three textures are original, dry and mono."""
from electrical import *
def close_detail():
    # Air moves around each chromed chair foot as the listener passes it.
    # A little flex in the hollow tubing develops after the glide. No scrape
    # across the floor or chair movement implied by the second resonance.
    for short,frequencies in [('l',[430,736,1431,2110,3440,5320]),('r',[363,841,1290,1873,2870,4220])]:
        name='chair_pass_'+short
        r=seed(name)
        t=t_(.47)
        centre=r.uniform(.082,.126)
        rush=np.exp(-np.abs((t-centre)/.12)**1.65)
        y=.29*air(r,t,480,1800)*rush
        y+=.18*air(r,t,1860,6500)*rush**2*(.92+.16*drift(r,t,35))
        y+=.11*air(r,t,140,460)*rush**.86
        for dt,g,speed in [(0,.83,1),(.028,.31,1.06),(.075,.22,.98)]:
            at=centre+dt+r.uniform(-.006,.006)
            flex=whack(r,frequencies,.069,speed,.14,1300,5500,.006)
            put(y,at,flex,g)
        out(name,y)
    # Distinct from the existing low filament tone, so MIX can ride the hiss
    # in independently as the pendant fills the frame.
    name='filament_bed_00'
    r=seed(name)
    t=t_(11.5)
    phase=TAU*120*t+.032*drift(r,t,.85)
    edge=(.73+.24*np.cos(phase)+.12*np.cos(2*phase+.42))
    s=air(r,t,2130,6200,3)*edge*(1+.18*drift(r,t,3.4)+.13*drift(r,t,21))
    s+=.28*air(r,t,6000,8700,3)*np.maximum(0,np.sin(phase+.83))**3
    grains(r,s,.1,11.3,188,2420,8900,.0017,.39)
    s*=.95+.16*drift(r,t,.66)
    out(name,s,loop=.5)
if __name__=='__main__':close_detail()

def settle():
    # A single bent plywood seat under load. Repeated stick-slip events
    # slow as the seat drops its last fraction of a millimetre.
    r=seed('oak_settle')
    t=t_(.51)
    y=.077*air(r,t,136,620)*decay(t,.19,.005)
    put(y,0,whack(r,[132,281,667,1028],.033,.98,.23,220,2310,.0035),.28)
    for at,gain,hold in [(0,.37,.181),(.234,.19,.129)]:
        u=t_(hold)
        h=np.sin(pi*u/hold)**.8
        slip=142+94*np.sin(pi*(u/hold)**.76)+8*np.sin(68*u)+13*drift(r,u,69)
        angle=np.cumsum(slip)*TAU/SR
        dry=np.tanh(1.9*(np.sin(angle)+.51*np.sin(2*angle+.34)+.22*np.sin(4*angle)))
        dry+=.34*air(r,u,316,2070)*(np.maximum(0,np.sin(angle))**4)
        dry+=.17*np.sin(angle*3.24+.13)
        put(y,at,dry*h*(.84+.18*drift(r,u,45)),gain)
    for at,gain in zip([.009,.029,.054,.096,.165,.255,.313],[.26,.22,.29,.24,.15,.18,.11]):
        put(y,at,whack(r,[185,301,537,726,1280],.028,r.uniform(.94,1.06),.32,480,3680,.002),gain)
    out('oak_settle',band(y,112,3890,3))
    # One drop on dry laminate. The board resonates and the water spatters.
    # No entrained bubble or secondary puddle note.
    r=seed('table_drop')
    t=t_(.228)
    y=.68*whack(r,[327,518,873,1231,2706],.021,1.04,.52,960,6310,.0015)
    y=np.pad(y,(0,len(t)-len(y)))
    y+=.34*air(r,t,1580,8880)*decay(t,.00177,.0001)
    y+=.15*shift(t,2560,1270,.0038)*decay(t,.0032,.00008)
    for at in [.0035,.0049,.0073,.0111,.0152]:
        u=t_(.014)
        put(y,at,air(r,u,3450,9700)*decay(u,.00092,.00008),.096*np.exp(-at/.022))
    out('table_drop',y)

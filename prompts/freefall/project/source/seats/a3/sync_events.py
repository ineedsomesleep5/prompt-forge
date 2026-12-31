"""Resolve every O2 event to a distinct acoustic attack (plus one continuous skid)."""
from a3io import *
import freefall_common as fc
import collections,json

def point(e):
    return np.array([e[k] for k in ('x','y','z')],float)
def stamp_cache(root):
    return motion_inputs(json.loads((root/'seats/o2/cache/current.json').read_text(encoding='utf-8-sig')))

def motion_inputs(registry):
    # O1 excludes O2's quick comparison bakes from formal scene snapshots.
    return {k:v for k,v in registry.items() if not k.endswith('q')}

def apply(t):
    t.ring_hits=[]
    t.clatters=[]
    t.late=[]
    t.cloud=[]
    t.routes=[]
    t.event_cache={}
    t.evidence={}
    t.envelope=None
    if not t.events:return
    ev=t.events
    cache={f'{lo}-{hi}':stamp_cache(path) for lo,hi,path in t.ranges}
    cues={key:motion_inputs(registry) for key,registry in t.inputs_by_range.items()}
    t.event_cache={'picture':cache,'audio':cues,'same':cache==cues}
    if not t.event_cache['same']:print('Temporary picture and cue versions differ',t.event_cache,flush=True)
    t.envelope=ev.get('per_half_frame')
    single={'last_wire_snaps':('snap','snap'),'power_cable_tears':('power','power cable tear'),
           'shudder':('shudder','shudder'),'touch':('chip','chipping corner'),'ball_hits_floor':('touch','touch'),
           'ball_shatters':('star','star fracture'),'ball_bursts_sideways':('break','stage compression'),
           'frame_rocks':('rock','frame rocks'),'frame_tips_over_and_hits':('tip','frame tips'),
           'hero_skid_and_spin_starts':('skid','skid'),'hero_stops':('stop','stop')}
    qty=collections.Counter()
    t.lamps=[]
    t.hits=[]
    for idx,e in enumerate(ev['events']):
        k=e['kind']
        f=float(e['frame'])
        pos=point(e)
        g=float(e['strength'])
        p=float(t.pan(f,pos,.9))
        j=qty[k]
        qty[k]+=1
        if k=='wire_parts':
            t.markers['ping'+str(j+1)]=f
            voice='strand '+str(j+1)
        elif k in single:
            key,voice=single[k]
            t.markers[key]=f
            t.evidence[key]=(f,p,g)
            if key=='chip':t.chip_pan=p
        elif k=='lamp_dies':
            voice='lamp %02d'%len(t.lamps)
            t.lamps.append((f,pos))
        elif k=='hero_bounce':
            voice='last drop bounce %d'%len(t.hits)
            t.hits.append([f,p])
        elif k=='big_crystal_lands':
            voice='land %03d'%len(t.cloud)
            t.cloud.append((f,p,g,voice))
        elif k=='late_tick':
            voice='late tick %02d'%len(t.late)
            t.late.append((f,p,g,voice))
        elif k.endswith('_clatters'):
            voice='frame clatter %02d'%len(t.clatters)
            t.clatters.append((f,p,g,voice))
        elif k.endswith('_lands'):
            voice='rib buckle %d'%len(t.ring_hits)
            t.ring_hits.append((f,p,g,voice))
        else:raise ValueError(f'Unmapped event {k} f{f}')
        dt=float(fc.phys(f))-float(e['t'])
        t.routes.append(dict(index=idx,kind=k,voice=voice,frame=f,clock_error_sec=round(dt,7)))
    if t.hits:
        t.markers['bounce']=t.hits[0][0]
        t.markers['spin']=t.markers['skid']+1.30
    if t.cloud:
        large=[r for r in t.cloud if 620<r[0]<635]
        if large:t.markers['load']=max(large,key=lambda r:r[2])[0]
    if t.envelope:
        shape=t.envelope
        t.evidence['breaking_kg']=round(float(np.sum(shape['breaking_kg'])),3)
        t.evidence['landing_contacts']=int(np.sum(shape['landing_n']))
    if qty['wire_parts']!=3 or not len(t.lamps) or not len(t.hits):raise ValueError('Incomplete event sheet')
    print('O2 timed events',len(t.routes),'lamp outs',len(t.lamps),'hero',len(t.hits),
          'glass',len(t.cloud),'ring',len(t.ring_hits),'clatter',len(t.clatters),
          'largest impact',t.markers.get('load'),flush=True)

def envelope(t,a,b,key):
    """Turn half-frame energy into a smooth gain ride of at most three dB."""
    if not t.envelope:return 1.
    s=t.envelope
    fr,amp=np.asarray(s['frame']),np.asarray(s[key])
    pick=(fr>=a)&(fr<=b)
    window=np.hanning(11)
    level=np.convolve(np.log1p(amp),window/window.sum(),mode='same')
    full=max(float(level[pick].max()),.001)
    curve=-1.35+2.8*level/full
    sample=np.arange(round((b-1)*2000)-round((a-1)*2000))/2000.+a
    edge=np.clip(np.minimum(sample-a,b-sample)/2.,0.,1.)
    return np.power(10.,edge*np.interp(sample,fr,curve)/20.).astype('f')

def report(record):
    attacks={c['name']:c for c in record['cues']}
    aligned=[]
    for cue in record.get('routes',[]):
        onset=(attacks[cue['voice']]['first_sample']/2000.)+1.
        aligned.append(dict(**cue,attack=round(onset,5),error=round(onset-cue['frame'],5)))
    return aligned

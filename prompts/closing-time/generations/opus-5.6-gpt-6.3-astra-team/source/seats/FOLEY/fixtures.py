"""Per-event starter takes. Timing is from CAMERA, local flickers from LIGHT's lamp report.
Causal: if a shared bank powers several small fittings, no sound from a fitting
can precede the relevant actual event. Only co-located fallback models can match.
"""
from electrical import *
from collections import Counter
import json, os
def lamps_for(e,lamps):
    k=e['id'];kind=e['type']
    if k=='DIRECTORY':
        rows=[x for x in lamps if x['ev']==k and x['kind'] in ('sign','tube')]
        if len(rows)!=1:
            raise RuntimeError('Select the assembled B directory patch in lamps.json before refreshing.')
        d=rows[0]
        times=sorted(set(d['hits']))
        if (not times or d['fate']=='dead' or times[0]!=e['frame'] or
            d.get('on')!=e['frame'] or d.get('off')!=e['end'] or len(times)!=3 or times[-1]>=e['end']):
            raise RuntimeError('The directory switch in this assembly differs from the current B patch.')
        return 'event',rows
    if kind=='arrow':
        # SHELL's sign is powered through F1, but the starter is audible
        # before F1. Only the sign on this specific early feed can match.
        peers=[x for x in lamps if x['kind']=='sign' and x['ev']==e['bank']
            and x['fate']=='early' and np.linalg.norm(np.subtract(x['pos'],e['pos']))<.25]
        if len(peers)!=1:raise RuntimeError('Need one early arrow object from the selected assembly')
        p=peers[0];hits=sorted({f for f in p['hits'] if f<p['on']})
        if not hits or min(hits)!=e['frame']:
            raise RuntimeError('Arrow timing differs from this frozen assembly. Use the next lamp bake.')
        return 'early sign',[dict(p,hits=hits)]
    # Stable shared event IDs always win, including dead lamps.
    direct=[x for x in lamps if x['ev']==k and x['kind'] in ('sign','tube','neon')]
    if direct:return 'event',direct
    # Some versions of SHELL use the parent bank ID, especially the greybox.
    anchors=[x for x in lamps if x['ev']==e.get('bank') and x['kind']==kind and np.linalg.norm(np.subtract(x['pos'],e['pos']))<1.18]
    if anchors:return 'co-located bank member',anchors
    # When the geometry isn't in the master yet, use LIGHT's model for the correct
    # event and report the provisional timing explicitly. Never guess master names.
    import power
    c=power.curve(kind,k,'audition_'+k,fate='ok')
    return 'provisional curve',[dict(ev=k,name='',kind=kind,hits=c.hits,fate=c.fate)]
def spark(r,t):
    z=air(r,t,1330,10800)*(.66+.34*tone(120,t))
    z+=.23*shift(t,r.uniform(3500,4700),r.uniform(916,1940),.007)
    z*=decay(t,.018,.00031)
    return z
def directory_take(r,anchors,start):
    # A small metal return behind the thin diffuser. Three distinct attacks
    # keyed to the applied lamp patch, each quieter than the previous one.
    # The last attempt seats the starter, with a short residual glass ring.
    y=blank((anchors[-1]-start)/ct.FPS+.13)
    for i,f in enumerate(anchors):
        at=(f-start)/ct.FPS
        x=blank(.126)
        starter(r,x,0,.52,(3,14,8)[i])
        put(x,.00025,whack(r,[982,1890,3270,4088,5188],.0125,r.uniform(.98,1.03),.60,1410,9900,.0011),.65)
        u=t_(.104)
        put(x,.0005,fade((tone(1340,u)+.57*tone(2896,u)+.40*tone(4966,u))*decay(u,.021,.0005),.0002,.009),.108)
        x=band(x,650,11800)
        put(y,at,x/np.max(abs(x)),(.95,.59,.395)[i])
    return y
def lamp_report():
    project=BASE.parents[1].resolve()
    pick=os.environ.get('CT_MIX_ASSEMBLY')
    if pick:
        folder=Path(pick).resolve()
        if not Path(pick).is_absolute() or not folder.is_relative_to(project):
            raise ValueError('CT_MIX_ASSEMBLY must be an absolute directory in this project')
        report=folder/'lamps.json'
        if not report.is_file():
            raise FileNotFoundError('No lamps.json in selected assembly: '+str(folder))
        return report
    master=project/'master'/'lamps.json'
    # Only the assembled scene is authoritative. The common file is overwritten
    # by isolated development tests, so use it only before the first master exists.
    source=BASE/'checks'/'source_lamps.json'
    if master.exists():return master
    return source if source.exists() else Path(ct.COMMON)/'lamps.json'
def fixtures():
    path=lamp_report()
    raw=path.read_bytes() if path.exists() else b'[]'
    lamps=json.loads(raw)
    info=dict(path=path.relative_to(BASE.parents[1]).as_posix(),sha256=hashlib.sha256(raw).hexdigest())
    print('Lamp report',info)
    lamps=lamps.get('lamps',[]) if isinstance(lamps,dict) else lamps
    events=ct.events()
    # Reject a stale sign bake before replacing any printed source.
    for e in events:
        if e['type']=='arrow' or e['id']=='DIRECTORY':lamps_for(e,lamps)
    report={}
    for e in events:
        if e['type'] not in ('tube','neon','sign','arrow'):continue
        k=e['id'];neon=e['type']=='neon'
        source,peers=lamps_for(e,lamps)
        if source=='event' and any(p.get('on')!=e['frame'] or p.get('off')!=e['end'] for p in peers):
            # A newer event table may move a lamp before the next master is baked.
            # Evaluate LIGHT with the same object names and fate on the updated wiring.
            import power
            peers=[dict(x, hits=power.curve(x['kind'],k,x['name'],fate=x['fate']).hits) for x in peers]
            source='event retimed'
        hits=Counter(f for x in peers for f in x['hits'] if e['frame']<=f<e['end'] and x['fate']!='dead')
        anchors=sorted(hits)
        gas=Counter(f for x in peers if x['kind']=='neon' and x['fate']!='dead' for f in x['hits'] if f in hits)
        has_starter=any(hits[f]>gas[f] for f in anchors)
        # Record one short feed relay at frame 0 even for a failed lamp.
        d=.262+((max(anchors)-e['frame'])/ct.FPS if anchors else 0)
        r=seed('fixture'+k)
        y=blank(d)
        relay(r,y,0,r.uniform(.93,1.21),.49)
        dead=all(x['fate']=='dead' for x in peers)
        if k=='DIRECTORY':y=directory_take(r,anchors,e['frame'])
        for j,fr in enumerate(anchors if k!='DIRECTORY' else []):
            at=(fr-e['frame'])/ct.FPS
            level=(.48+.28*np.sqrt(hits[fr]/max(hits.values())))*r.uniform(.8,1.1)
            if at>2.0:level*=.33
            u=t_(r.uniform(.069,.169))
            if gas[fr]:
                put(y,at,spark(r,u),level*.58)
                grains(r,y,at,.036,int(r.integers(7,16)),1940,11700,.00164,.15*level)
                put(y,at+.001,whack(r,[634,1238,2253,4162],.009,1,.44,1760,7300,.002),level*.57)
                z=(tone(240,u)+.78*tone(360,u)+.66*tone(600,u)+.28*tone(1080,u)+.29*air(r,u,1355,3680))
                put(y,at,fade(z*decay(u,.054,.002),.001,.012),level*.13)
            if hits[fr]>gas[fr]:
                gain=level*(.61 if gas[fr] else 1)
                starter(r,y,at,gain,int(r.integers(0,len(STARTERHITS))))
                put(y,at,fade((tone(360,u)+.48*tone(120,u)+.4*air(r,u,333,1164))*decay(u,.04,.003),.001,.019),level*.116)
        f='lamp_'+k.lower()
        out(f,np.tanh(y*1.57))
        report[k]=dict(source=source,kind=e['type'],uses_starter=has_starter,file=f,dead=dead,hits=anchors,objects=len(peers),active=sum(x['fate']!='dead' for x in peers),
                       local_samples=[int((fr-e['frame'])*SR//ct.FPS) for fr in anchors],
                       lamp_names=[x['name'] for x in peers])
    path=BASE/'checks'/'lamp_hits.json'
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(report,indent=1),encoding='utf8')
    temp.replace(path)
    (BASE/'checks'/'lamp_source.json').write_text(json.dumps(info,indent=1),encoding='utf8')
    print('Fixture groups',Counter(x['source'] for x in report.values()),'object count',len(lamps),'local hits',sum(len(x['hits']) for x in report.values()))

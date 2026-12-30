"""Verify actual samples at individual lamp stutters, plus match to the master."""
from verify import *
def run(candidate=None):
    if candidate:assert candidate.isalnum() and candidate.startswith('v6')
    hits=load(CHECKS/'lamp_hits.json')
    doc=load(CHECKS/'lamp_source.json') if (CHECKS/'lamp_source.json').exists() else {}
    stamp=BASE.parents[1]/doc.get('path','common/lamps.json')
    current=stamp.exists() and doc.get('sha256')==sha(stamp)
    print('Latest light report',stamp.name,'matches',current)
    lamps=load(stamp) if current else []
    keyed={x['name']:x for x in lamps}
    stereo={x['id']:x['onset_ms'] for x in load(SOUND/'qc'/(candidate+'_placement.json' if candidate else 'placement.json')) if x['priority']}
    sheet=ct.events()
    pinned=load(SOUND/'qc'/(candidate+'.json' if candidate else 'last_build.json'))
    manifest=SOUND/(pinned['comparison']['source_manifest'] if candidate else 'foley.json')
    assert pinned['sources']['foley.json']==sha(manifest)
    if pinned.get('assembly') and pinned['sources']['foley.json']==sha(manifest):
        archived=(BASE.parents[1]/pinned['assembly']/'events.json').resolve()
        if archived.is_relative_to(BASE.parents[1]) and archived.exists() and sha(archived)==pinned['sources']['events.json']:
            sheet=load(archived)['events']
    E={x['id']:x for x in sheet}
    active={r['id']:Path(r['file']).stem for r in load(manifest)['events']
            if r['id'] in hits and r['role']!='bed'}
    assert set(active)==set(hits)
    rows=[]
    for k,row in hits.items():
        e=E[k];y=readdry(active[k])
        if current and row['source']=='event':
            wanted=sorted({fr for n in row['lamp_names'] for fr in keyed[n]['hits'] if keyed[n]['fate']!='dead' and e['frame']<=fr<e['end']})
            assert row['hits']==wanted,k
        if current and row['source']=='early sign':
            p=keyed[row['lamp_names'][0]]
            assert row['hits']==sorted({f for f in p['hits'] if f<p['on']})
            assert row['hits'][0]==e['frame']
        for fr,p in zip(row['hits'],row['local_samples']):
            a=p+round(.012*SR)
            value=abs(y[p:a]).max()
            idx=np.flatnonzero(abs(y[p:a])>.2*value)
            assert len(idx)>0 and value>amp(-54), (k,fr,value)
            # The first 20 percent crossing is an upper bound when a preceding
            # ring is still decaying. Use the propagation log for context only.
            dt=1000*idx[0]/SR
            rows.append(dict(id=k,frame=fr,source=row['source'],local_sample=p,
                head_peak_db=round(db(value),2),first20_ms=round(dt,3),event_direct_plus_local_ms=round(dt+stereo.get(k,0),3)))
    savecsv('stutter_'+candidate+'.csv' if candidate else 'stutter_sync.csv',rows)
    print('Checked',len(rows),'starts across',len(hits),'groups, minimum 12ms peak',min(d['head_peak_db'] for d in rows),
          'latest crossing',max(d['first20_ms'] for d in rows),'ms')
    print('Groups',Counter(x['source'] for x in hits.values()),'unmatched', [k for k,v in hits.items() if 'provisional' in v['source']])
if __name__=='__main__':run(sys.argv[2] if len(sys.argv)==3 and sys.argv[1]=='--candidate' else None)

from pathlib import Path
import json,sys
root=Path(__file__).resolve().parent
cue=root/'cues.json'
c=json.loads(cue.read_text())
b=json.loads((root.parent/'shared/beats.json').read_text(encoding='utf-8-sig'))
names=c['frame_names']
extra=c.get('extra_names',[])
more=c.get('more_names',[])
if len(more)!=len(b.get('more',[])):
 print('Review new hits in more:',b.get('more',[])[len(more):]);assert '--apply' not in sys.argv
assert len(extra)==len(b.get('extra',[]))
assert b['fps']==30 and b['frames']==1800 and len(b['beats'])==len(names)
if 'world_order' in c:assert [x['world'] for x in b['beats']]==c['world_order']
c['world_order']=[x['world'] for x in b['beats']]
if c.get('more_labels')!=[x['text'] for x in b['more']]:
 print('Review changes in more before importing')
 for n,(old,new) in enumerate(zip(c['more_labels'],b['more'])):
  if old!=new['text']:print(n,old,'->',new['text'])
 assert '--apply' not in sys.argv
frames={name:x['frame'] for name,x in zip(names,b['beats'])}
assert list(frames.values())==sorted(frames.values()) and frames['board']==1
frames.update({name:x['frame'] for name,x in zip(extra,b['extra'])})
frames.update({name:x['frame'] for name,x in zip(more,b.get('more',[]))})
for name,(parent,offset) in c['extra_frames'].items():frames[name]=frames[parent]+offset
for name,f in frames.items():
 if abs((f-1)/30-c['anchors'].get(name,0))>.00001:print(name,c['anchors'].get(name),'->',f)
 c['anchors'][name]=(f-1)/30
c['timing']=b['status']
print(b['status'])
if '--apply' in sys.argv:
 events=c.pop('events')
 cue.write_text(json.dumps(c,indent=2)[:-2]+',\n  "events": [\n    '+',\n    '.join(map(json.dumps,events))+'\n  ]\n}\n')
 rows=['# Chess War cue sheet','',b['status'],'','|Frame|Seconds|Anchor|Action|','|--:|--:|---|---|']
 for k in sorted(frames,key=frames.get):
  desc=b['beats'][names.index(k)]['text'] if k in names else b['extra'][extra.index(k)]['text'] if k in extra else b['more'][more.index(k)]['text'] if k in more else {'ice_return':'Drums return as time snaps back','hook':'Close chess strike and bass drum','crack':'Single crack after silence'}[k]
  rows.append(f"|{frames[k]}|{c['anchors'][k]:.3f}|{k}|{desc}|")
 (root/'CUES.md').write_text('\n'.join(rows)+'\n',encoding='utf8')

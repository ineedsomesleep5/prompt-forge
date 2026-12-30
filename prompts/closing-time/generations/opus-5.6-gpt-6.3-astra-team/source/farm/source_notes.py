"""Build receipt-derived technical notes for the actual delivery."""
from imaging import *
import collections
from boundaries import sections
from patches import H_SHA,H_DIAGNOSTIC
MIX_V6='d09a59a143b40ea56c5a6eb1bcc868d9f8bdf2eeaab953129a0d30102bae1c01'
base=ROOT/'frames'
def load(path):return json.loads(local(path).read_text('utf-8-sig'))
def frame_ranges(frames):
    numbers=sorted(set(frames))
    return spans(numbers).replace(',',', ').replace('-','–') or '—'
def history():
    """Only published work and previously imported proofs, excluding draft/test renders."""
    prior=collections.defaultdict(dict)
    for path in sorted((base/'logs').glob('*.json')):
        row=load(path)
        if not row.get('done') or not row.get('tag'):continue
        kind='air' if row['tag'].endswith('_air') else 'main'
        for f in frange(row['done']):
            prior[(kind,f)][row['ticket']]=row['tag']
    for path in sorted((base/'approval').glob('*.json')):
        approval=load(path);folder=ROOT/'bench/candidate'/approval['name']
        for entry in approval['passes']:
            kind='air' if entry['air'] else 'main'
            if not entry['proof']:continue
            for f in frange(entry['proof']):
                row=load(framefile(folder/('air_records' if entry['air'] else 'records'),f,'json'))
                prior[(kind,f)][row['ticket']]=row['tag']
    return prior
def report(record,mix_sha):
    assert mix_sha==MIX_V6
    rows=record['rows'];parts=sections();prior=history()
    boards=collections.defaultdict(list);changes=collections.defaultdict(list)
    samples=collections.defaultdict(list);versions={};redone=collections.defaultdict(list)
    for k,r in rows.items():
        f=int(k);main=r['main'];zone=main['tag'][0]
        versions[zone]=main['tag']
        assert parts[zone]['first']<=f<=parts[zone]['last']
        for kind in ['main','air']:
            if kind not in r:continue
            x=r[kind];name=x['tag']
            gpu=x['device'].replace("['","").replace("']","").strip()
            boards[(kind,x['machine'],gpu)].append(f)
            samples[(zone,kind,x['samples'])].append(f)
            earlier=prior.get((kind,f),{})
            if set(earlier)-{x['ticket']}:redone[kind].append(f)
            for patch in x.get('patch_ids') or []:changes[(kind,patch[:12])].append(f)
        if r.get('correction'):
            changes[('grade',r['correction']['name'])].append(f)
    text=['## Render and audio sources','',
          f'The encoder read sound/final_mix.wav, approved mix v6. SHA-256 before and after encode was `{mix_sha}`.','',
          'All ranges are inclusive and numbered from 1. A main frame is one native 1920×1080 Cycles render. The air pass supplies light shafts for selected frames. Samples are per pixel.','',
          '| Pass | Worker | Device | Count | Final frames |','|---|---|---|---:|---|']
    for (kind,worker,dev),fs in sorted(boards.items()):
        text.append(f'| {kind} | {worker} | {dev} | {len(fs)} | {frame_ranges(fs)} |')
    text+=['','### Samples by section','','| Source | 96 main | 64 main | 24 air | 12 air |','|---|---|---|---|---|']
    for z in 'ABCDEFGH':
        if z not in versions:continue
        columns=[frame_ranges(samples[(z,kind,n)]) for kind,n in [('main',96),('main',64),('air',24),('air',12)]]
        text.append('| '+versions[z]+' | '+' | '.join(columns)+' |')
    text+=['','### Replaced frames and retained handles','',
           'An earlier production render or approved proof also exists for the following frame numbers. Only the last accepted takes appear in the film. Standalone tests are excluded.','',
           '- Main pass '+frame_ranges(redone['main'])+'.','- Air pass '+frame_ranges(redone['air'])+'.','',
           'F supplies 745–867, including its handles 865–867 in both passes. G begins at 868. This changes which section supplies those frames along the same continuous camera path. The six replacement hashes are recorded in frames/fg_override.json.','',
           '### Changes after the section files were sealed','',
           '| Section | Applied change |','|---|---|',
           '| A | Local suppression of isolated bright samples on the moving moon reflection, 1–96. |',
           '| B | Headless mannequins. Local moon reflection cleanup, 97–110, including a softer falloff at 98 and 101. The surrounding strike pulses remain. |',
           '| C | Headless mannequins. |',
           '| D | Headless mannequins. Arcade dressing hidden through 475, visible from 476. Frames 574–576 retained the same visible state. Smooth scene-linear gain from 1.000 to 0.977 over 553–576. |',
           '| E | Headless mannequins. |',
           '| F | Headless mannequins. Smooth scene-linear gain from 1.000 to 1.01341 over 844–867. |',
           '| G | Range begins at 868. |',
           '| H | The h_zero lamp correction applies to every main frame. Indirect clamp rises from 4 to 40 over 1106–1200. The light tree switches off at 1345. Replaced 1105–1107, 1190, 1300 and 1438–1440. |','',
           'The brightness ramps and local spot cleanup preserve the original EXRs and depth. They precede the final grade and per-frame grain. Lighting changes run after loading the approved section. H air remains independent.','',
           'The H diagnostic printed by each corrected main render was `'+H_DIAGNOSTIC+'`.','',
           '| Pass | Script ID or adjustment | Applied to frames |','|---|---|---|']
    for (kind,key),fs in sorted(changes.items()):
        label={'a71eadeb23ac':'headless','efad862925fe':'arcade',H_SHA[:12]:'h_zero'}.get(key,'')
        text.append(f'| {kind} | {label} `{key}` | {frame_ranges(fs)} |')
    return '\n'.join(text)+'\n'
def append_notes(mix_sha):
    checks=ROOT/'final/CHECKS.md'
    source=base/'final_manifest.json'
    record=load(source);doc=report(record,mix_sha)
    assert record['frames']==1440 and len(record['rows'])==1440 and record['rows']['867']['main']['tag']=='F_v2d'
    assert record['rows']['868']['main']['tag']=='G_v2f' and record['rows']['1440']['main']['patch_ids']==[H_SHA]
    fg=load(base/'fg_override.json')['receipts']
    for q in fg:
        row=record['rows'][str(q['f'])]
        assert row['air' if q['pass']=='air' else 'main']['sha256']==q['new']
    native=load('final/native.json');joins=load('final/joins/changes.json')
    assert native['manifest_verified'] and native['pairs']==joins['pairs']==1439
    doc+=f"""
The frame-level manifest is frames/final_manifest.json, SHA-256 `{digest(source)}`. Each row links the source file and device, render ticket, sample count, main and air hashes, corrections, grade recipe and delivered PNG hash.

### Displayed-frame checks before compression

All 1,439 transitions were measured. The 160×90 Rec.709 luma grid detected {native['changes']['0.75']['max_pairs_in_one_second']} opposing pairs per second at 75% coverage and {native['changes']['0.25']['max_pairs_in_one_second']} at 25%. Threshold is 25 display levels. Blank frames {len(native['blank'])}. Whole-frame brightness warnings without a nearby light cue {native['uncued']}. The largest mean step was {native['max_step'][0]:.2f} at frame {native['max_step'][1]}.

The motion-compensated comparison is in joins/CHECK.md and joins/curve.png. Its more sensitive local peak detector flags {len(joins['unmatched'])} changes with no nearby light cue. Moving edges, reflections, occlusion and local sign strikes also produce peaks.
"""
    listening=ROOT/'sound/LISTENING.md'
    if listening.is_file():doc+='\n'+listening.read_text('utf-8-sig').strip()+'\n'
    original=checks.read_text('utf8').split('\n## Render and audio sources')[0].rstrip()
    write(checks,original+'\n\n'+doc)

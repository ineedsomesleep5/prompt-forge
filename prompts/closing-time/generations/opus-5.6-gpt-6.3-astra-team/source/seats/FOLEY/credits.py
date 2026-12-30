"""Create the portable credit block from the merged ledger, live cues, and scripts named in the ledger."""
from pathlib import Path
import csv,hashlib,json,re
from collections import defaultdict
here=Path(__file__).resolve().parent
sound=here.parents[1]/'sound'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
    with (sound/'LEDGER.csv').open(encoding='utf-8-sig',newline='') as stream:
        table={r['name']:r for r in csv.DictReader(stream)}
    q=read(sound/'qc'/'last_build.json')
    assert q['published'] and q['sources']['foley.json']==sha(sound/'foley.json')
    current={r['file'] for r in read(sound/'foley.json')['events']}
    assert current=={'dry/'+key for key in q['effects']['dry_files']}
    assert current<=set(table), 'Merge every active take into the delivery ledger first'
    refs={Path(k).stem:r for k,r in table.items() if r['licence']=='CC0 1.0'}
    rows=[];used=defaultdict(list)
    for k in sorted(current):
        r=table[k]
        assert r['link'].endswith(('/build.py','/relay_revision.py')) and (sound/r['link']).is_file()
        assert q['effects']['dry_files'][Path(k).name]==sha(sound/k)
        for key in re.findall(r'(\w+)\.ogg',r['where_used']):
            assert key in refs and refs[key]['author'] in r['author']
            used[key].append(k)
            rows.append([refs[key]['name'],refs[key]['link'],k])
    for k,r in refs.items():
        assert 'freesound.org/people/' in r['link'] and (sound/r['name']).is_file()
        assert ('spectrum reference only' in r['where_used'])==(k not in used)
    # Checked against electrical.py, details.py, machines.py, fixtures.py and dsp.grain.
    notes={
        'clock':('Clock ticks, including the last three.', 'Cut 32 ms around individual ratchet contacts. Varied their speed and mixed them with a synthesized dial and spring. The last tick omits the pawl return.'),
        'switch':('Main contactors, banks switching on and off, and the escalator starting, jamming and slipping.', 'Slowed short steel impacts and layered them with synthesized relay, cabinet and drive sounds.'),
        'starter':('Bank starts, fluorescent tubes, shop signs, menu lights and the food court arrow.', 'Cut 29 ms contacts, varied their speed and placed them at starter attempts. Added glass resonances and electrical chatter.'),
        'tube':('Power-up of the 28 CRT televisions.', 'Separated the 66 ms switch and 41 ms return contacts, retimed them and added a synthesized degaussing pulse, static and line whine.'),
        'drip':('Water drops into puddles.', 'Cut 53 ms around single impacts, varied the playback rate and added rising bubble tones. The tabletop drop and coffee ripples were synthesized separately.')}
    if 'dry/lamp_directory.wav' in used['starter']:
        notes['starter']=(notes['starter'][0].replace('shop signs,','shop signs, the directory light box,'),notes['starter'][1])
    assert set(notes)==set(used)
    def cells(k):
        r=refs[k]
        n=int(r['link'].rstrip('/').split('/')[-1])
        title=r['where_used'].split(' | ')[0]
        return f"[{n}]({r['link']}) | {title} | {r['author']} | {r['licence']}"
    lines=['## Sound credits','',
        'Five Freesound recordings contribute short details to the film. Each was released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Astra FOLEY used mono excerpts, filtered them and faded their edges before layering them with sounds made in code. The excerpt lengths below refer to the original recordings before changes in playback speed.','',
        '### Recordings in the film','',
        '| Freesound ID | Title | Uploader | Licence | Heard in | Treatment |',
        '|---|---|---|---|---|---|']
    for k,(where,method) in notes.items():lines.append(f'| {cells(k)} | {where} | {method} |')
    lines+=['','### Original sound and music made in code','',
        '| Family | Work | Credit |','|---|---|---|',
        '| Clock and small movements | Clock mechanism, hand flex, thread release, dust and glass grit. | Astra FOLEY |',
        '| Power and lighting | Contactor housings, relay chatter, transformer and conduit vibration, fluorescent ballasts, faulty choke, mercury lamps, neon, filaments and pendant light. | Astra FOLEY |',
        '| Shops and displays | Record groove, spinner, turntable, satin ribbon, television electronics and snow, arcade boot sounds, original chip phrases, coins and claw machine. | Astra FOLEY |',
        '| Ride and escalator | Rocket motor, chaser relays, dust, original ride tune, moving steps, comb, handrail, motor load, jam and rollback. | Astra FOLEY |',
        '| Photo booth and building | Flash charger, four discharges, paper feed, security camera, fan, vents, receipts, leaves, palm fronds and crushed cup. | Astra FOLEY |',
        '| Food court and water | Puddle resonances, wooden chair creak, tabletop drop, paper cup seam, steam and coffee ripples. | Astra FOLEY |',
        '| Original PA music | Original 91.5 BPM score with piano, nylon guitar, bass, brushes, vibraphone and plate reverb. | Astra MIX |',
        '| Tape and loudspeakers | Mono tape drag, flutter, dropouts and motor rundown, four ceiling speaker feeds, loose trim and a torn cone. | Astra MIX |',
        '| Acoustic space and mix | Building atmosphere, stereo room responses for the clock, concourse, court, shops, escalator, gallery, food court and cup, spatial mix and master. | Astra MIX |','',
        '### Recordings measured for reference only','',
        'These eight recordings were used for spectrum comparisons. None of their audio appears in the film.','',
        '| Freesound ID | Title | Uploader | Licence |','|---|---|---|---|']
    for k in sorted(set(refs)-set(used),key=lambda k:refs[k]['where_used'].lower()):
        lines.append('| '+cells(k)+' |')
    assert len(refs)==13
    for prefix in ('ir/','music/'):
        assert all(r['author']=='Astra MIX' and r['licence']=='made by Astra' for n,r in table.items() if n.startswith(prefix))
    lines+=['','The file-by-file source and processing ledger is '+chr(96)+'sound/LEDGER.csv'+chr(96)+'.','']
    tmp=sound/'CREDITS.md.tmp'
    tmp.write_text('\n'.join(lines),encoding='utf8');tmp.replace(sound/'CREDITS.md')
    with (here/'checks'/('credits_'+q['version']+'.csv')).open('w',newline='',encoding='utf8') as out:
        w=csv.writer(out);w.writerow(['recording','page','active_derivative']);w.writerows(rows)
    print(q['version'],{k:len(v) for k,v in used.items()},'references',len(set(refs)-set(used)), 'verified WAVs',len(current))
if __name__=='__main__':run()

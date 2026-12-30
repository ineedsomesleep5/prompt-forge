"""Join production and review evidence and attach observations, without changing a frame."""
import json,hashlib,csv
from pathlib import Path
base=Path(__file__).resolve().parents[2]
out=base/'board/preview'
def load(p):return json.loads(p.read_text('utf-8-sig'))
def digest(p):
    with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
note={}
def explain(frames,description):
    for f in frames:
        assert f not in note
        note[f]=description
explain([36,51], 'Clock hand moving and settling at the top of the dial.')
explain([189], 'Ceiling light over the pretzel stand. The fixture file records B1_N and WEST hits.')
explain([307,309,312,314], 'Letters of the record sign. Its B tube has the flutter setting.')
explain([369,371], 'The television bank lights and settles. Several sets and the sign fire in quick succession.')
explain([393], 'Passing the fine, bright strokes of the television sign.')
explain([514], 'Cabinet screen pulse in the arcade. A CAB_02 lamp hit is recorded.')
explain([618,654,656], 'Escalator treads and the handrail moving against each other across the lower frame.')
explain([670,685,686,700,701,717], 'Photo booth flashes decay across the escalator and floor. The edges follow the four shutter cues.')
explain([744,747], 'Ceiling strips crossing the frame in the fast turn. Native crops in EF_tubes.png show uninterrupted movement.')
explain([845,847,852,854,856,858], 'The food court arrow pulses as the camera turns. Its first event is at 843.')
explain([872], 'The edge of the food court sign and the red indicator on its right.')
explain([1010,1025], 'Overhead tubes start at staggered times behind the chairs.')
explain([1051,1052], 'Close chair legs pass between the camera and the bright tubes.')
explain([1281], 'A distant shop light along the left wall. An ARCADE fixture hit is recorded.')
explain([1322,1346], 'Decay from the B5 and F1 shutoffs immediately before these frames.')
explain([1385,1395,1396,1397,1398,1400,1402,1403,1408], 'Each coincides with a drop in the active lamp count in the old preview. Production uses the new H light curves.')
explain([1440], 'Old preview cup brightness change. The corrected native last step is 0.021 in magnitude on the same projected patch.')
d=load(out/'v2_spikes.json')
assert d['pairs']==1439 and digest(base/'common/events.json')==d['events_sha256']
u=d['without_start']
unknown=set(u)-note.keys()
if unknown:print('REVIEW REQUIRED',sorted(unknown))
source=load(base/'master/v2lock/audit/production_inserts.json')
assert len(source)==576 and sorted(source)==[f'f{n:04d}'for n in range(1,577)]
for name,v in source.items():assert digest(base/'seats/CAMERA/out/v2lockframes'/(name+'.png'))==v['preview_sha256']
p=base/'sound/mix_v5.wav'
assert digest(p)=='a32160be2f587b4c36572ef688f84e75d03f52e33228d8c2fcd16246957b840b'
r=load(out/'v2_measured_motion.json')['measurements']
e=load(out/'v2_joins/changes.json')
cuts=[q for q in e['items'] if q['join']]
assert [q['frame'] for q in cuts]==[97,277,421,577,745,868,1105]
body=['# Closing Time  /  v2 review copy','',
'**Check the ending against the production frames.** The GPU review stopped at 01:29. Its cup brightens on the last frame. LIGHT corrected the production scene at load. The original change of +12.732 display levels on a projected patch of cup wall is now −0.021. The same 2,295 positions on the cup were used on each frame. See [the corrected proof](last_three.png), [original proof](last_three_before.png) and [native sample values](Hcorrected_cup.csv).',
'',
'The [60-second review](v2.mp4) has 1,440 frames at 24 fps, 480 × 270 pixels and mix v5. Frames 1 to 576 are downsampled from the 96-sample graded production images. The remaining 864 frames are 8-sample Cycles renders without the separate air pass, final grade, grain or motion blur. Changes in render quality can affect the measurement at 577. The [native join sheet](native_joins.jpg) shows the graded result, including the visibility switch at 476 and new F/G join at 868.',
'',
'## Motion and light checks','',
'The [primary curve](v2_curve.png) and [camera-corrected curve](v2_curve_keyed.png) measure all 1,439 changes. [Every flagged frame](v2_spikes.md) lists exact starts and ends separately. The [CSV](v2_spikes.csv) includes adjacent cues and lamp hits. [Flash measurements](v2_flash.txt) use the preview. Repeated dark and bright escalator stripes can register many separate swings without a single coordinated flash.',
'','|First frame of section|Mean absolute change|99.9th percentile|','|---|---:|---:|']
for q in cuts:body.append(f"|{q['join']}  {q['frame']}|{q['mean']:.2f}|{q['p999']}|")
body+=['','## Every flagged frame without an event start','',f'{len(u)} flags across both methods. {len(d["without_start_or_end"])} have neither a start nor an end in the event list. A fixture strike and a whole event are counted separately.','', '|Frame|Observed change|','|---|---|']
for f in u:body.append(f'|{f}|{note.get(f,"Inspect the four-frame crop.")}|')
body+=['','## Measured holds','', 'The longest continuous span with median tracked motion under six 1080p-equivalent pixels per frame in the central part of each review window. A centre measurement does not capture all motion at the edges.','','|View|Frames|Seconds|Median pixels per frame|','|---|---|---:|---:|']
for k,v in r.items():body.append(f"|{k.title()}|{v['hold'][0]}–{v['hold'][1]}|{v['duration_s']:.2f}|{v['median_px']}|")
body+=['','## File identity','',f"Review film `{digest(out/'v2.mp4')}`",'',f"Events `{d['events_sha256']}`",'',f"Stereo mix `{digest(p)}`"]
(out/'v2_REVIEW.md').write_text('\n'.join(body)+'\n',encoding='utf8')
print('v2 report',len(u),'non-start flags',len(unknown),'unreviewed')

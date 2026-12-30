"""Attach human-readable observations to native motion flags. No picture edits."""
import json,sys,collections
from pathlib import Path
name=sys.argv[1];assert name.isalnum()
root=Path(__file__).resolve().parents[2]
out=root/'board/preview'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
d=read(out/(name+'_spikes.json'))
q=read(out/(name+'_joins/changes.json'))
observed={}
def explain(frames,observation):
    for f in frames:
        assert f not in observed
        observed[f]=observation
explain([36,50,51,52,75],'Clock hand settling at the top of the face. The repeated measurements fall on or just after its moves.')
explain([189],'The panel above the pretzel shop lights. B1_N and WEST have recorded fixture strikes.')
explain([226],'The raised letters on the pretzel shop pass the top edge. Their positions and spacing remain continuous.')
explain([263],'A failing ceiling panel blinks once. SHELL_B4_S_Rs projects at (1509, 167), within nine pixels of the peak. The flicker is scheduled at 261 and its light pulse is two frames later in power.py.')
explain([310],'The bright letters of the record shop move across the frame. The tubes remain in place, and the B has a flutter curve.')
explain([367,369,371],'Successive sets in the television wall strike and change image.')
explain([669,670,671,685,686,687,700,701,702,716,717,718],'The four photo booth flashes and their reflections fall away. Escalator steps and rails move across the lower part of the shot.')
explain([751,752],'The fast pan carries storefronts and overhead strips across the frame. WEST_BAR also strikes at 751.')
explain([809],'The tail of the rocket brightens. Its lamp MACHINES_RIDE_Furnace projects at (1402, 940), one pixel from the peak.')
explain([845,847,851,852,854,856,858],'Repeated pulses of the food court arrow. The sign first lights at 843.')
explain([895],'The palm lights green following the previous strike. FROND_01 has a hit on this frame.')
explain([925],'The Final Day panel dims after MENU_01 lit at 923.')
explain([930],'A lit palm frond passes the ceiling in the peak area. The menu behind the trunk also pulses.')
explain([1011],'F3 ceiling strips flicker behind the chairs. A hit on F3 occurs on this frame.')
explain([1240],'The near green table edge passes down through the bottom of the picture at y=1071. Its motion is continuous through the crop.')
explain([1298],'The right overhead strip goes dark one frame after B3 shuts down. B3_BAR_2 projects to (1131, 79).')
explain([1300,1302],'A dim overhead strip briefly relights and goes dark. SHELL_B4_BAR_0 has a hit at 1300 and projects within 13 pixels of both peaks.')
explain([1322],'The right end of the strip reflected on the floor goes dark one frame after B5 shuts down.')
# Later observations
candidates=[r for r in d['peaks'] if not r['start']]
unknown=[r['frame'] for r in candidates if r['frame'] not in observed]
print('Awaiting inspection',unknown)
content=['# Closing Time  /  Native continuity report','',
 f"Compared {d['pairs']:,} consecutive pairs of 1920 × 1080 graded images, through frame {q['items'][-1]['frame']}. Frame numbers below identify the later picture. The residual measures display luma on a 0–255 scale after compensating for camera motion.",
 '',f"[Primary curve]({name}_curve.png) · [Camera and lens correction]({name}_curve_keyed.png) · [Peak ledger]({name}_spikes.md) · [Detailed measurements]({name}_spikes.csv)",'',
 '## Section transitions','',
 '|First frame|Section|Mean|Local median|99.9th percentile|Local median|','|---:|---|---:|---:|---:|---:|']
for r in q['items']:
    if r['join']:content.append(f"|{r['frame']}|{r['join']}|{r['mean']:.2f}|{r['mean_base']:.2f}|{r['p999']}|{r['p999_base']:g}|")
content+=['','The first clock lights and the fashion sign are deliberate cue changes at 97 and 421. The poster and tube motion on the fast turn at 745 appears on both sides of the transition. The primary native measurement there is 4.50 against a median of 4.45. Matching crops are in [the overhead strip sheet](EF_tubes.png).',
 '','## Observations on every peak with no event start','',
 f"Either measurement can flag a change. There are {len(candidates)} without an exact event start, {len(d['without_start_or_end'])} without either an event start or end, and {len(d['without_cue_within_one'])} without either edge within one frame. Lamp strikes and event endings are still listed. A mark alone does not establish a fault.",'',
 '|Frame|Seconds|Observation|','|---:|---:|---|']
if q['items'][-1]['frame']>=1107:
    content.insert(content.index('## Observations on every peak with no event start'), 'The corrected F/G transition is at 868. The pink sign leaves before the change. The small chain still ends in the accelerated pan. Both motion checks are below threshold at 868 and 1105. [The production join sheet](native_joins.jpg) includes the visibility change at 476 and [the G/H contact sheet](chairs_1102.jpg) shows all six boundary images.\n')
for r in candidates:content.append(f"|{r['frame']}|{(r['frame']-1)/24:.3f}|{observed.get(r['frame'],'Inspection pending')}|")
content.extend(['',f"Timing file SHA-256 `{d['events_sha256']}`"])
# Include summary measurements after the final picture has been delivered.
if name=='final' and d['pairs']==1439:
    import csv,hashlib
    metric=read(out/'camera_metrics.json')
    inspection=read(root/'master/v2e/audit/master.json')
    clear=inspection['clearance']
    assert metric['n']==1440 and inspection['first']==1 and inspection['last']==1440
    assert not (clear['bad'] or clear['unknown'])
    content[5:5]=['',
        '[Clock through escalator](final_sheet1.jpg) · [Escalator through cup](final_sheet2.jpg) · [Speed and rotation](camera_speed.png)',
        '',f"The camera reached {metric['vmax']:.3f} m/s and {metric['omax']:.2f}°/s with {metric['rmax']:.2f}° maximum roll. The [inspection master](../../master/v2e/audit/master.json) clearance test covered all camera positions. Its closest solid was {clear['object']} at frame {clear['closest_frame']}, {clear['minimum']*100:.2f} cm away. Steam and motes were excluded. This checks camera clearance only."]
    manifest=root/'master/v2lock/audit/native_frames.json'
    if manifest.is_file():
        all_frames=read(manifest)
        assert sorted(all_frames)==[f'f{f:04d}' for f in range(1,1441)]
        receipts=hashlib.sha256(manifest.read_bytes()).hexdigest()
        content.extend(['','## Source checks','',
         'The [native receipt list](../../master/v2lock/audit/native_frames.json) records all 1,440 RGB images. The verifier compared the graded PNG hashes with the grade and adjustment receipts and checked the section hashes and required patches. The measurements apply to those images before encoding.',
         '',f'SHA-256 of the receipt list `{receipts}`'])
    tracks=out/'final_measured_motion.json'
    if tracks.is_file():
        measurements=read(tracks)
        content.extend(['','## Central feature motion in the rendered take','',
         measurements['method'],'',
         '|Area|Frames|Seconds|Median shift per frame in pixels|','|---|---|---:|---:|'])
        for obj,b in measurements['measurements'].items():
            i,j=b['hold']
            content.append(f"|{obj if obj=='TV' else obj.title()}|{i}–{j}|{b['duration_s']:.2f}|{b['median_px']}|")
        content.extend(['','[Measurements by frame](final_measured_motion.json). Tracked features include moving objects. A central measurement cannot describe the entire frame.'])
    if tracks.is_file():
        from rings import project
        p,q=project(1260),project(1440)
        start=project(1381)
        content.extend(['',f"The cup row includes the slow push. Its projected coffee surface grows from {p[2]} pixels across at 1260 to {q[2]} at 1440. During the final 2.5 seconds the centre moves from {start[:2]} to {q[:2]} and the span changes from {start[2]} to {q[2]} pixels."])
    flash_file=out/'final_flash.txt'
    if flash_file.is_file():
        lines=flash_file.read_text(encoding='utf-8-sig').splitlines()
        if len(lines)==3 and '633: 53.0%' in lines[0] and '0.0 flashes' in lines[2]:
            content.extend(['','## Light changes and motion','',
             'The [LIGHT diagnostic](final_flash.txt) sampled a 64 × 36 grid across all native frames. In the second starting at 633, 53.0% of cells registered at least three repeated local changes. This exceeds its 25% local threshold on the moving escalator treads. The separate directional test counted zero alternating quarter-screen flashes. The test is a screening measurement and cannot certify viewing safety.'])
    cup=out/'final_cup.csv'
    if cup.is_file() and (out/'final_shutdown.csv').is_file():
        with cup.open(newline='') as f: samples=list(csv.DictReader(f))
        assert [int(r['f']) for r in samples]==list(range(1345,1441))
        stable=[r for r in samples if int(r['f'])>=1370]
        largest=max(stable,key=lambda r:abs(float(r['offset'])))
        tail=', '.join(f"{float(r['green']):.3f}" for r in samples[-3:])
        content.extend(['','## The last ten circuits and three ticks','',
         'The [coffee contact sheet](final_rings.jpg) shows the surface at all ten cues and at three, six and nine frames after each. Reflections reveal the first eight rings. The last two are much fainter as the ceiling lights disappear, especially the final one.','',
         'The [shutdown sheet](final_shutdown.jpg) compares the room before and after each scheduled shutoff. [Whole-frame and regional luma](final_shutdown.csv) and [projected cup readings](final_cup.csv) are available by frame.',
         '',f"The projection follows 2,295 samples of the same patch of cup wall. After the music ends at 1369, the largest change in its mean green channel is {float(largest['offset']):+.3f} at frame {largest['f']} on a 0–255 scale. Frames 1438–1440 read {tail}. This isolates the wall from the steam, ripples and darkening background."])
    if (out/'release_camera.json').is_file() and (out/'release_tracks.json').is_file():
        movie=read(out/'release_camera.json')
        clock=read(out/'release_tracks.json')
        assert movie['n']==clock['vide']['count']==1440
        assert all(clock[k]['presented_seconds']==60 for k in ['vide','soun'])
        assert movie['receipt_sha']==receipts
        assert movie['sha256']==hashlib.sha256((root/'final/closing-time.mp4').read_bytes()).hexdigest()
        content.extend(['','## Independent MP4 readback','',
         '[Release](../../final/closing-time.mp4) · [Container timing](release_tracks.json) · [Decoded samples](release_camera.jpg) · [Source comparisons](release_camera.csv) · [Summary](release_camera.json)',
         '',f"MP4 SHA-256 `{movie['sha256']}`",
         '','The container presents 60.000 seconds of video and audio. Its stereo 48 kHz audio edit starts after 1,024 priming samples. The video decoder returned 1,440 frames in presentation order at 24 fps, 1920 × 1080, with every timestamp at the expected multiple of 1/24 second. This readback checked the audio timing tables only.',
         '',f"Each decoded frame was compared against the matching source PNG and each immediate neighbour using mean absolute BT.709 luma differences at 320 × 180. Across all frames the mean difference was {movie['mean']:.3f} on a 0–255 scale. The largest was {movie['largest']['current']:.3f} at frame {movie['largest']['frame']}. Ties or closer neighbours occurred on {len(movie['wrong_or_tied'])} frames. There were {len(movie['repeated'])} exact repeats of the previous full-resolution luma plane. This check verifies order at the measured resolution."])
(out/(name+'_REVIEW.md')).write_text('\n'.join(content)+'\n',encoding='utf8')

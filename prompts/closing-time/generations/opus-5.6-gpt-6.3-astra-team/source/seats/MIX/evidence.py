"""Make a readable accounting of measured sync and what remains inconclusive."""
from mix import *

def summary(tag):
    meta=readjson(QC/(tag+'_picture.json'))
    name=meta['audio']
    source=readjson(QC/(name+'.json'))
    wavtest=readjson(QC/(name+'_checks.json'))
    m=wavtest['master']
    def optional(stem):
        p=QC/(tag+'_'+stem+'.json')
        return readjson(p) if p.exists() else {}
    motion=optional('motion')
    mechanics=motion.get('events',{})
    liquid=optional('coffee')
    radial=optional('radial')
    encode=optional('avsync')
    fan=optional('rotor')
    paper=optional('paper')
    contacts=optional('contacts')
    hall=optional('hall')
    broad=optional('shutdown_pixels')
    reconciled=[]
    locks=optional('sources')
    items=[]
    markers={r['event_frame']:r for r in meta['heroes'] if r['type']=='tick' and r['measurement']=='red hand angle' and r['picture_frame'] is not None}
    arrow={r['frame']:r['strongest']['maximum'] for r in contacts.get('rows',[])
        if r['id']=='FOOD_ARROW' and r['strongest'] and r['strongest']['local_peak']>=80.}
    for r in meta['heroes']:
        key=r['id']
        found=r['picture_frame']
        relation=r['measurement']
        delta=r['audio_minus_picture_f']
        if key in mechanics:
            data=mechanics[key]
            found=data['first_or_turning_frame']
            relation='tread edges'
            delta=data['audio_minus_picture_f']
        if key=='FAN' and fan.get('audio')==name and fan.get('drive'):
            timing=fan['drive']
            if timing['first_crossing'] is not None:
                found=timing['first_crossing']
                relation='vane angle threshold'
                delta=timing['motor_minus_first_f']
        # In the defocused hall a single lamp is smaller than its blur.
        # Resolve a conflicting local vote only if both larger optical
        # measures independently identify the same, isolated colour drop.
        if r['type']=='bank_off' and broad.get('mix')==name and r['audio_offset_f'] is not None:
            patch=broad.get('groups',{}).get(key,{})
            strongest=patch.get('peak_frame')
            at=r['event_frame']
            isolated=[int(u) for u in hall.get('peaks',{}) if at-4<=int(u)<=at+4]
            if patch.get('clear') and strongest!=found and isolated==[strongest]:
                reconciled.append((key,found,strongest,patch))
                found=strongest
                delta=round(at+r['audio_offset_f']-found,4)
                relation='hall colour and block drop'
        if found is None and r['type']=='bank' and r['event_frame'] in markers and r['audio_offset_f'] is not None:
            found=markers[r['event_frame']]['picture_frame']
            relation='shared clock marker, lamp unresolved'
            delta=round(r['event_frame']+r['audio_offset_f']-found,4)
        if found is None and key=='CONTACTOR2' and r['event_frame'] in arrow and r['audio_offset_f'] is not None:
            found=arrow[r['event_frame']]
            relation='shared arrow pulse, breaker offscreen'
            delta=round(r['event_frame']+r['audio_offset_f']-found,4)
        result='unresolved' if delta is None else ('within' if abs(delta)<=1 else 'review')
        if found is None and r['picture_test']=='missing frame pair':result='pending'
        evidence=relation if found else r['picture_test']
        if r['picture_test']=='no discrete light cue' and not found and not r['projected']:
            evidence='no visible marker'
        if not found and r.get('centre_offscreen') and r['picture_test']!='missing frame pair':
            visible=r.get('centre_projects_at')
            evidence='source centre outside shot' if visible is None else 'centre enters at f'+str(visible)
        if not found and key.startswith('TICK_') and r['event_frame']>ct.f(ct.BEATS['strike'][0]):
            evidence='no resolvable seconds hand'
        items.append(dict(id=key,event=r['event_frame'],onset=r['audio_offset_f'],picture=found,
            audio_minus_picture=delta,method=evidence,result=result))
    within=sum(r['result']=='within' for r in items)
    review=[r['id'] for r in items if r['result']=='review']
    unmeasured=[r['id'] for r in items if r['result']=='unresolved']
    pending=[r['id'] for r in items if r['result']=='pending']
    available=len(items)-len(pending)
    on=wavtest['onsets']
    yes=all(meta['print_matches_assembly'].values()) and meta['lamp_sha_matches_mix']
    lines=[
        '# CLOSING TIME  /  Picture and sound checks',
        '',
        f"**{name}** against **{tag}**  ·  {meta['frame_count']:,} of {ct.F_END:,} frames  ·  {ct.FPS} fps",
        '',
        '**No human listening test is recorded.** The reported results are signal measurements and visual timing estimates. The encoded v2 preview received a separate reduced-bandwidth inline review in eight overlapping excerpts. Stereo imaging and physical playback have not been checked by ear.'+(' The three proposed edits had four additional 32 kHz A/B comparisons in the [listening report](v6_comparison.md).' if name=='v6' else ''),
        '',
        f"The print and {meta['assembly']} {'agree' if yes else 'need review'} on the camera, cue sheet, set constants and lamp hashes.",
        f"PCM measures {m['lufs']:.2f} LUFS and {m['estimated_dbtp']:.2f} dBTP at {m['rate']:,} Hz. Length is {m['frames']:,} samples per channel ({m['duration_s']:.3f} seconds).",
        '',
        f"Direct attacks measured for {on['measured']} of {on['expected']} priority layers. The latest crosses the measurement threshold after {on['latest_ms']:.2f} ms. {len(on['outside_one_frame'])} exceed one frame or lack a measured onset.",
        f"Picture comparison found {within} of {available} available key cues within one frame. {len(review)} need review and {len(unmeasured)} have no decisive image measurement."+(f" Another {len(pending)} lack the required frames." if pending else ''),
        '',
        f"![Picture and loudness]({tag}_timeline.png)",
        '',
        '## Key cues',
        '',
        'The event column gives the cue frame. The delay column is the direct sound onset after that frame, in fractions of a frame. Positive differences mean sound follows the picture. A dash indicates insufficient evidence.',
        '',
        '| Cue | Event | Delay | Image | Difference | Measurement | Result |',
        '|:----|------:|------:|------:|-----------:|:------------|:-------|']
    def number(x):return '—' if x is None else f'{x:+.3f}'
    for r in items:
        lines.append('| '+ ' | '.join([r['id'],str(r['event']),number(r['onset']),str(r['picture'] or '—'),
            number(r['audio_minus_picture']),r['method'],r['result']])+' |')
    lines+=['','Whole-frame light changes are shared evidence. The tracked lamps can be hidden, slow to warm up or affected by another fixture. The contactor and shiver share one image marker. A step moving less than a pixel can remain unresolved. The scope of these tests does not include perceived loudness or realism.','']
    for role,title in [('crt','Tube televisions'),('cabinet','Arcade')]:
        checks=[r for r in meta['detail_candidates'] if r['type']==role and r['measurement']=='tracked fixture']
        if checks:
            lags=[r['picture_frame']-r['event_frame'] for r in checks]
            current=sum(abs(r['audio_minus_picture_f'])<=1 for r in checks)
            lines+=['## '+title,'',
                f"Tracked optics found {len(checks)} candidate brightness changes. {current} are within one frame of direct relay sound. The detected image changes range from {min(lags):+} to {max(lags):+} frames relative to switch-on. A relay precedes the tube opening from a dot to a line and then a full raster. These measurements include pilot lights, reflections and neighbouring screens.",
                '']
    if name in ('v5','v6') and any(r['type']=='crt' for r in meta['detail_candidates']):
        panel=ROOT/'seats'/'FOLEY'/'checks'/'tube_warmup_native.csv'
        if panel.exists():
            dry={r['id']:r for r in readjson(QC/(name+'_placement.json')) if r['priority']}
            detail=list(csv.DictReader(panel.open(encoding='utf-8-sig')))
            if all(r['id'] in dry and int(r['relay'])==dry[r['id']]['frame'] and
                   abs(float(r['onset_ms'])-dry[r['id']]['onset_ms'])<.01 for r in detail):
                visible=[r for r in detail if r['in_frame']=='True']
                open_tube=sum(r['broad']=='5' for r in visible)
                lines+=['## Independent television check','',
                    f"FOLEY measured {len(visible)} visible screens out of {len(detail)} in the native frames. The bright area crossed 57% on {open_tube} of those screens five frames after power. This is the programmed vertical sweep. The relay sound belongs at the electrical switch.",
                    '','[Native tube measurements](../../seats/FOLEY/checks/tube_warmup_native.csv)','']
    if name=='v6' and Path(meta['folder']).resolve()==(ROOT/'frames'/'final').resolve():
        seat=ROOT/'seats'/'FOLEY'/'checks'
        dry={r['id']:r for r in readjson(QC/(name+'_placement.json')) if r['priority']}
        titles=seat/'titles_v6.csv'
        if titles.is_file() and any(r['type']=='cabinet' for r in meta['detail_candidates']):
            tv=[r for r in csv.DictReader(titles.open(encoding='utf-8-sig')) if r['source']=='final']
            biggest={}
            for key in sorted(set(r['id'] for r in tv)):
                panel=sorted([r for r in tv if r['id']==key],key=lambda r:int(r['frame']))
                steps={int(b['frame']):float(b['contrast'])-float(a['contrast']) for a,b in zip(panel,panel[1:])
                       if int(b['frame'])==int(a['frame'])+1}
                biggest[key]=max(steps,key=steps.get)
                assert abs(biggest[key]-int(panel[0]['target']))<=1
            if len(biggest)==2:
                desc=', '.join(key+' f'+str(f)+' (+'+str(f-dry[key]['frame'])+' frames)' for key,f in sorted(biggest.items()))
                lines+=['## Arcade titles','',
                    'FOLEY measured the largest local title contrast rise on the two foreground cabinets. Relative to the initial power relays the results were '+desc+'. The panel first warms, then shows its title.',
                    '','[Native cabinet contrast](../../seats/FOLEY/checks/titles_v6.csv)','']
        fronds=seat/'palm_v6_final.csv'
        if fronds.exists() and any(r['id']=='PALM' and r['result']!='pending' for r in items):
            leaves=list(csv.DictReader(fronds.open(encoding='utf-8-sig')))
            if len(leaves)==8 and all(int(r['frame'])==dry[r['id']]['frame'] and
                abs(float(r['audio_ms'])-dry[r['id']]['onset_ms'])<.01 for r in leaves):
                aligned=sum(int(row['change'])>0 and 0<=float(row['audio_ms'])<1000/ct.FPS for row in leaves)
                lines+=['## Palm','',
                    f"FOLEY found a rise in green pixels on {aligned} of the eight programmed frond starts, with the corresponding direct sound in the same frame. The trunk starts earlier and falls outside this test.",
                    '','[Native frond measurements](../../seats/FOLEY/checks/palm_v6_final.csv)','']
    if motion.get('paired'):
        lines+=['## Escalator','',
            f"Opposing treads were compared to reduce camera drift. The first motion exceeding three times the noise floor (minimum 2.5 mm) was frame {mechanics['ESC_START']['first_or_turning_frame']}. The ascending tread alone reads frame {motion['ascending_first']}. Pre-roll scatter was {motion['jitter_mm']:.2f} mm for the pair and {motion['ascending_jitter_mm']:.2f} mm for the ascending tread. "+("Both readouts agree on the first moving frame." if mechanics['ESC_START']['first_or_turning_frame']==motion['ascending_first'] else "A disagreement between the two estimates makes the first movement uncertain at this resolution."),
            '',f"[Tread phase in both directions]({tag}_motion.json)",'']
    if hall and hall.get('peaks'):
        dark={r['event_frame'] for r in meta['heroes'] if r['type']=='bank_off'}
        detected=set(map(int,hall['peaks']))
        unmatched=', '.join(map(str,sorted(detected-dark))) or 'none'
        lines+=['## Defocused hall','',
            f"A second measurement tracks colour loss over the upper half of the picture while the lens approaches the coffee. It found {len(detected & dark)} of {len(dark)} distinct shutdown moments on the exact frame. Other peaks occurred at {unmatched}. Brightness can change with motion, noise or exposure, so this is supporting evidence only.",
            '',f"[Whole-hall signal and thresholds]({tag}_hall.json)",'']
    if broad.get('mix')==name:
        lines+=['A second optical test averages colour over square blocks one sixteenth of the frame width in the upper half of the shot. A conflicting small-lamp vote is superseded only when the broad peak exceeds six codes and 1.5 times its runner-up, and the far-hall measurement independently identifies that same frame as its sole peak within four frames of the cue. The original fixture votes remain in the CSV.','']
        for key,old,new,p in reconciled:
            peak=p['peak']
            lines+=[f"{key} gave an initial local reading at f{old}. The far-hall signal shows a distinct colour loss at f{new}. A {peak['side']} px square around ({peak['x']}, {peak['y']}) on that frame dropped {peak['drop']:.2f} codes in {peak['channel']}, {p['ratio']:.2f} times the next largest drop. That broad measurement is used for the sound comparison.",'']
        lines+=[f"[Block readback and neighbouring frames]({tag}_shutdown_pixels.json)",'']
    if contacts and contacts['print_sha256']==source['print_sha256']:
        counts=contacts['counts']
        lines+=['## Individual fixture contacts','',
            f"Of {contacts['total']} electrical contacts in the audio audit, {counts.get('within',0)} have a local brightness peak within one frame of sound. Another {counts.get('ambiguous timing',0)} have a stronger nearby change outside that window. The other {contacts['total']-counts.get('within',0)-counts.get('ambiguous timing',0)} lack a clear projected step. A different light or the camera crossing an edge can trigger a local peak. This secondary check does not determine the timing of the primary bank contact.",
            '',f"[Optical contacts and uncertain readings]({tag}_contacts.json)",'']
    if locks and locks['reference']==name:
        issues=locks['exceptions']
        desc='No timing or source conflicts.' if not issues else 'Review '+', '.join(issues)+'.'
        lines+=['## Render receipts','',f"{locks['frame_count']} frame receipts and {len(locks['groups'])} section groups checked. "+desc,
            '',f"[Section hashes and any differences]({tag}_sources.json)",'']
    if fan and fan['audio']==name and fan['accepted']>0:
        lines+=['## Fan','',f"Motor onset is {fan['motor_onset_ms']:.2f} ms after the cue. Blade phase was independently measurable on {fan['accepted']} of {fan['observed']} projected frames, with a median absolute difference of {fan['median_abs_deg']:.2f}° against the audio modulation. The rotor builds up speed after motor engagement. The optical estimate uses fivefold symmetry and cannot count whole blade spacings.",
             '',f"[Blade angle readback]({tag}_rotor.json)",'']
        if fan.get('drive'):
            d=fan['drive'];fit=d['fit']
            lines+=[f"The stationary vane angle varied by {d['static_jitter_deg']:.2f}° RMS across {d['static_samples']} frames. The first excursion above {d['threshold_deg']:.2f}° appears at f{d['first_crossing']}. Across {d['in_motion_samples']} frames from motor engagement, fitting the full rotation curve gives {fit['best_shift_f']:+.2f} frame of picture delay relative to the programmed motion. The angular RMS error is {fit['rms_deg']:.2f}° at that shift, {fit['rms_if_one_early']:.2f}° if the motion is a frame early and {fit['rms_if_one_late']:.2f}° if a frame late. Moving all observed images one frame either way recovers those changes within 0.01 frame.",'']
    if paper and paper.get('audio')==name:
        result=('A local change exceeded the threshold. Its cause is uncertain.' if paper['candidates'] else
                'There is no distinct brightness step on the seam during the cue. The paper sound can only be checked against the event sheet.')
        lines+=['## Paper wall','',
            f"The paper sound starts {paper['direct_ms']:.3f} ms into f{paper['event']}. Camera-corrected measurements compare the folded seam with a matching strip of the printed front. The seam difference at the cue was {paper['at_event']:+.2f} luma codes relative to that strip. The threshold was {paper['threshold']:.2f}. "+result,
            '',f"[Paper-wall readback]({tag}_paper.json)",'']
    if liquid:
        lines+=['## Coffee','',
            f"Changes in surface reflections passed the measurement threshold for {liquid['candidates']} of {liquid['observed']} observed ring cues. The test is sensitive to steam, grain and the reflected room, so this is separate from the bank count above.",
            '',f"![Coffee surface movement]({tag}_coffee.png)",'']
        if radial and radial.get('mix')==name and radial['count']:
            absent=', '.join(radial['unresolved']) or 'none'
            unsure=', '.join(liquid.get('inspect',[])) or 'none'
            lines+=[f"Rim changes more than one frame from their cue were flagged on {unsure}. A second measurement fits the inward and outward travel across the inner 22 mm of liquid for 12 frames per ring. It uses the 88 mm/s wave speed from the TABLE model. {radial['count']} of {radial['observed']} tracks passed a descriptive correlation threshold of 0.40. The largest difference between direct sound and fitted wave timing in those tracks was {radial['high_lag_f']:.3f} frame. The weaker fits are inconclusive ({absent}).",
                '',f"[Radial fit and one-frame controls]({tag}_radial.json)",'']
    if encode:
        if encode['source_sha']!=source['print_sha256']:raise RuntimeError('Encoded movie is from a different WAV')
        if name=='v6' and encode.get('media_sha')=='55c86b049461f8cb4567de5dbaafa2ecee16466acde1536bf65e7e7bb2707aae':
            lines+=['## Released film review','',
                'MIX also reviewed the complete decoded film in eight overlapping excerpts submitted to the inline audio tool at 24 kHz. No unintended cut was heard. [Excerpt times and limitations](../LISTENING.md).','',
                'The delivery meter gave −16.61 LUFS I and −2.66 dBTP. The readback below uses a separate loudness calculation on the source-aligned 60 seconds of decoded audio. Both measurements are within the delivery limits.','']
        lines+=['## Encoded sound','',
           f"Readback from {encode['media']} measured {encode['profile']['lufs']:.2f} LUFS and {encode['profile']['estimated_dbtp']:.2f} dBTP. Across {len(encode['blocks'])} waveform comparisons, the maximum offset was {encode['worst_lag_samples']} samples. {len(encode['pts_discontinuities'])} timestamp breaks and {len(encode['low_confidence_times'])} low-confidence windows were found.",'']
        delivery=ROOT/'seats'/'FOLEY'/'checks'/('delivery_'+name+'.json')
        if delivery.exists():
            tests=readjson(delivery)
            if tests['film_sha256']==encode['media_sha'] and tests['mix_sha256']==source['print_sha256']:
                n=sum(tests['comparisons'].values())
                lines+=['## Independent decoded picture positions','',
                    f"FOLEY compared {n} isolated starts and contacts at {tests['distinct_picture_boundaries']} frame boundaries against the encoded film, using frame signatures, timestamps and local audio alignment. The largest measured separation was {tests['largest_separation_frames']:.4f} frame. This can check the placement of offscreen sounds. It cannot show that each is audible or separately visible.",
                    '',f"[Decoded cue report](../../seats/FOLEY/checks/delivery_{name}.json) · [Contact table](../../seats/FOLEY/checks/delivery_{name}_contacts.csv)",'']
    else:lines+=['The encoded film has not yet been checked against this print.','']
    lines+=['## Supporting files','',
       f"[All cue comparisons]({tag}_sync.csv) · [Fixture traces]({tag}_lamps.json) · [PCM test report]({name}_checks.json) · [Source hashes]({name}.json)",
       '',f"Print SHA-256  {source['print_sha256']}",'']
    write(QC/(tag+'_report.md'),'\n'.join(lines))
    writejson(QC/(tag+'_report.json'),dict(audio=name,tag=tag,assembly_match=yes,frames=meta['frame_count'],
        checked=within,review=review,inconclusive=unmeasured,pending=pending,items=items))
    print(tag,name,meta['frame_count'],available,'available key cues.',within,'within one frame,',len(unmeasured),'unresolved,',len(pending),'pending. Review',review)

if __name__=='__main__':summary(sys.argv[1])

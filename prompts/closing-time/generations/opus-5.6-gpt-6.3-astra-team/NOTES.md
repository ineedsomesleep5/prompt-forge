# CLOSING TIME: how it was made

The director wrote these notes at delivery. The [checks](CHECKS.md) and the file sizes below refer to the [full-quality film](https://github.com/RezAIT00/agent-demos/releases/download/closing-time-scene/closing-time-full-quality.mp4). See the [credits](CREDITS.md) for the sources. Paths describe the original working folder.

## The film

A shopping mall that has been dead for thirty years wakes up at one minute to nine at night. One unbroken 60 second camera move: from the clock, through the hall, past a record shop, a wall of televisions, a clothes shop and an arcade, up a jammed escalator, along the gallery and into the food court, where one table is still lit and one cup of coffee is still hot. Then the lights go out again, bank by bank.

- File: `final/closing-time.mp4`
- 1920x1080, 24 frames per second, 1440 frames, exactly 60.0 seconds. H.264 High, yuv420p, bt709, 20.0 Mbit/s picture. AAC stereo, 48 kHz, 315 kbit/s sound. 152,416,931 bytes, starts playing before it is fully loaded (fast start)
- SHA-256 `55c86b049461f8cb4567de5dbaafa2ecee16466acde1536bf65e7e7bb2707aae`. Sound source: `sound/final_mix.wav`, mix v6, SHA-256 starts with `d09a59a143b4`
- One take: no cuts, no dissolves, no frame interpolation, no upscaling. Every frame was rendered at full size.
- No AI image, video or 3D generator was used. The render noise filter (Intel Open Image Denoise) is a trained neural network, but it only removes noise. Everything is built in Blender 5.2.3 (Cycles) by scripts, plus the CC0 material listed below.
- All shop names, products, films, games and brands are invented.

## Who made it

One director (Claude Opus 5.6) and exactly ten agents, all night, one seat each.

| Seat | Model | Work |
|---|---|---|
| 01 SHELL | Claude Opus 5.6 | the building: floors, ceilings, galleries, skylight, signs, directory |
| 02 LIGHT | Claude Opus 5.6 | 77 lamps and their start-up flicker, moonlight, air, colour grade, flash checks, the repair of the cup light |
| 03 SHOPS | Claude Opus 5.6 | record shop, video shop, clothes shop, arcade, neon; inspector of the finished frames |
| 04 DECAY | Claude Opus 5.6 | water, dust, leaves, rubble, dead palms, litter; inspector of the section joins |
| 05 TABLE | Claude Opus 5.6 | the hero table, cup, coffee, steam and the food court |
| 06 CAMERA | GPT-6.3 Astra | camera path, timing, assembly of all scene files, previews, difference curves |
| 07 MACHINES | GPT-6.3 Astra | clock, 28 televisions, arcade cabinets, rocket ride, escalators, photo booth |
| 08 RENDER | GPT-6.3 Astra | render queue, frame receipts, frame repairs, final encode |
| 09 FOLEY | GPT-6.3 Astra | sound effects, made in code and from five CC0 recordings |
| 10 MIX | GPT-6.3 Astra | music, room sound, mix and master |

## Time

- Start: 29 December 2026, 22:44 local time. All ten seats working by about 23:10.
- First full rough film: 00:01. All scene files closed: 01:00. First finished frame of the final render: before 00:46.
- Last finished frame: 04:30, 30 December. Film file written: 04:32. Accepted by the director: 04:35.

## How it was rendered

- The film is split into eight scene files (A to H) that share one camera, one list of 273 timed events and one lamp table, so that the joins do not show. Some objects at the joins were still missing on one side and were repaired during the night.
- Cycles path tracing at 1920x1080, 96 samples per pixel, 64 where the camera moves fast, motion blur of a 180 degree shutter, denoised. Moonbeams in the air are a separate pass with 12 or 24 samples, on 701 frames. Grade and film grain are added afterwards.
- **Which card rendered what:** all 1,440 picture frames and all 701 air frames were rendered on this PC's own RTX 4070 Ti. Two L4 cloud cards were requested as agreed, but they stayed in the queue all night and never started, so they rendered nothing. The team cancelled the queued work at 04:36.
- About 9 to 10 seconds per frame. Around 02:00 the render was running at 15 seconds per frame in real time, because it restarted Blender every ten frames; with turns of about 60 frames that was solved.

## Checks

**Checked by the director on the finished MP4**

- Decoded the whole file without an error. Picture size, frame rate, frame count, length, codec, colour tags, bit rate and fast start all match the plan.
- Looked at the decoded picture at full size every two seconds (31 frames), and at four frames around each of the seven joins. The joins were seen on contact sheets, F/G also at full size. No jump, no black frame, no broken object found.
- Compared decoded frames with the rendered frames: 34.6 to 41.4 dB, average brightness about 1 of 255 lower. That is normal loss from compression.
- Measured the decoded sound second by second. No gap, no clipping, highest sample -2.7 dBFS.

**Checked by the seats**

- RENDER: 1,440 frames decoded, no wrong time stamp, no blank frame. -16.61 LUFS, true peak -2.66 dBTP after AAC. No pair of opposite flashes that covers a quarter of the picture or more.
- SHOPS went through all 1,440 finished frames with contact sheets, full size samples and measurements. DECAY checked all seven joins. CAMERA measured all 1,439 steps from one frame to the next and looked at every marked peak.
- LIGHT: the cup stays steady to the last frame (86.9, 86.8, 86.9 of 255). Eight encoded frames match the rendered colours.
- MIX: the sound in the MP4 has zero offset against the approved mix in all 120 half-second windows. Of 53 key sounds, 42 can be measured in the picture, and all of these are within one frame (largest 0.85 frame). The other 11 follow the cue sheet but could not be measured.
- FOLEY repeated the timing check on the finished MP4: no key sound is more than one frame off, the largest offset is 0.89 frame.
- The smallest distance between camera and any solid object is 16.6 cm.

## Honest weak spots at delivery

- **No human has listened to the sound, and nobody has watched the film run.** MIX heard the sound of the finished MP4 from start to end through a listening tool, in eight stereo excerpts at 24 kHz. CAMERA heard an earlier mix, FOLEY only parts. No loudspeaker was used. The stereo image and the highest tones are therefore only measured. The picture was checked as still frames and by measurement.
- E/F join (f0745): a paper chain changes colour and some leaves appear while the camera turns very fast.
- F/G join (f0868): a short chain at the lower left disappears, and the reflection of the shoe shop in the glass changes slightly.
- B/C join (f0277): three small pieces of shop dressing change.
- C/D join (f0421): a few dim prizes in the claw machine appear.
- f0600: two old palm leaves on the floor look a little like caterpillars, and the floor to the right of the escalator is rather plain.
- f0793: many pale tile pieces in front have similar shapes.
- f1190: the damp patch on the floor behind the table looks slightly cloudy.
- Some of the chairs that stand upside down on the tables cut slightly into each other.
- The broom in the shop passes through a fallen letter.
- Invented names were searched by hand. That is weak evidence, not a guarantee, that none of them exists. HOLLIS JEWELERS is close to real jewellers, but it can't be read in the picture.
- The fast pans are very soft, because the camera turns quickly with a real shutter (for example f0336, f0480, f0744, f1056). The stops are sharp.
- Four photo booth flashes behind the curtain at frames 668, 684, 699 and 715 (27.8 to 29.8 seconds).
- The escalator steps flicker in small spots while they move (one second from f0633). LIGHT's own strict spot test marks 53 % of the picture, its limit is 25 %. A quarter of the picture never flashes together. This is not a certified test for photosensitive viewers.
- f0913: half of the food court gets darker for one frame. It is a planned lamp stumble.
- f1357 and f1358: the cup gets a little darker in two steps when the last food court lamps go out.
- The photo strip and its printer can be heard (f0720 to f0734), but not seen.
- The fountain water hardly glows in the first wide view.
- The last two rings in the coffee are faint.
- The lettering uses fonts from Windows and Office. These are not CC0. Their licence terms were not checked.

## Release copies

Each ZIP opens on its own in Blender 5.2.3. The eight scenes use the final section boundaries, including the extra three frames from F. The release copies include the mannequin changes, the arcade visibility keys and the correction to the last lights in H. Each opens on its test frame with the main pass at 96 samples. The film used 64 on some fast moves. F12 gives the main picture before the air pass, reflection clean-up, brightness ramps, grade and grain.

For the release, GPT-6.3 Astra unpacked each ZIP into an empty folder, reopened the scene, decoded every packed image and rendered one full-size frame in Cycles on the same RTX 4070 Ti. No linked libraries or external caches were needed. The table compares the new main render to the original raw EXR. Both went through the same grade with the same production air pass where applicable. Frame 1 is compared before the local reflection clean-up. The mean is over all RGB channel values on a scale of 0 to 255.

| Section | Film frames | Test frame | Packed images | Mean absolute difference |
|---|---|---:|---:|---:|
| A | 1–96 | 1 | 44 | 0.0160 |
| B | 97–276 | 181 | 62 | 0.0141 |
| C | 277–420 | 385 | 62 | 0.0196 |
| D | 421–576 | 457 | 45 | 0.0201 |
| E | 577–744 | 692 | 57 | 0.0179 |
| F | 745–867 | 781 | 56 | 0.0217 |
| G | 868–1104 | 985 | 51 | 0.0141 |
| H | 1105–1440 | 1345 | 43 | 0.0161 |

The renders differ slightly. The largest difference after grading was one level in any channel. Only these eight frames were rendered again. The team’s scripts have not been tested as a full rebuild from the public files.

## Credits and licences

The [credits](CREDITS.md) list the Poly Haven assets, the five CC0 recordings and the Windows and Office fonts used for lettering. The fonts are not CC0. No font files are included.

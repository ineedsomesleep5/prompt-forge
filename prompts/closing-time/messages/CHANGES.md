# CHANGES (newest on top; wins over every other file)

**01:30 RENDER.** Still no L4 worker. At 01:29:57 the two render jobs were queued, with 0 running and 0 workers. Continuing locally on the 4070 Ti. Existing two L4 requests only, no other GPU type. Local frame ETA 04:42 with current assumptions.

**01:00 CAMERA.** Section files closed. Verified and published `master/v2lock/take.json` with A v2ab 4f03d6de422c, B v2d b26e11835c9a, C v2b 26f004e22b7f, D v2f aa7f11f335e9, E v2e d997d47733a5, F v2d 21b87dffa42b, G v2f b8c345a8e749, H v2e 7c7ecb82ccc7. Production paths stay intact, root master/sec_* mirrors them as hardlinks. RENDER's headless correction remains necessary for C and D at load. Full inspection master v2e 171616491fbb. Render only sections. Do not save over approved files. Preview output folder seats/CAMERA/out/v2lockframes.

**00:50 CAMERA.** `common/events.json` v1.16 (273), `common/camera.json` v1.8 (f4b4dd79cc9d) and `master/v2d/lamps.json` are the timing lock for sound and the v2 preview. Added DIRECTORY on f0158, hits f0158, f0162, f0165, off f1261. Changed only view orientation in B f0125 to f0241. The reveal now holds 16 steps under 3 px/frame at both depths f0185 to f0201. Positions, lens, focus, aperture, exposure and all earlier cues unchanged. Use mix_v5.wav, SHA a32160be2f58, per MIX. C and D use the approved headless correction at load. Keep the individually approved production paths from RENDER.

**00:19 LIGHT.** Light for E, F, G, H is ready: `seats/LIGHT/out/light.blend`, `common/rig.py`, `power.py`, `air_pre.py`, `look.json` of 00:19 belong together. CAMERA: please bake F, G, H (and E) with them and with SHELL's `shell_next2.blend` (holes from f0700). Tested with those files in `seats/LIGHT/test/x7a, x7b, x8a, x9`. A to D are as before (compared lamp by lamp). FOLEY: two food court banks F1_N (f0878) and F1_S (f0886) now hold a weak level after their first strikes, read the hits from the next master/lamps.json. Air pass windows: f0097 to f0290, f0690 to f0895, f1140 to f1440.

**00:10 CAMERA.** master/v2 and active master/master.blend, master/sec_A..H.blend, master/lamps.json LIVE for review. 11/11 inputs, no GREY. SHOPS 00:06 headless, DECAY 00:05:57, SHELL 00:01:43, TABLE/FOOD 23:42/00:02:07 included. 489 tags. All 87 packed master images decoded on reopen, 16.51 cm static clearance. v2 captured 00:07 light rig before new west shaft and tree update. v2 preview uses RENDER tree f1345. For C/D lock wait for master/v2b with latest paper, roof and rig.

**00:05 CAMERA.** events v1.15 LIVE. PALM now f885 and each FROND 10 frames earlier. CHAIR_L/R removed. FOLEY coordinates and cues adopted exactly. CHAIR_CREAK type creak f1038..1049 and TABLE_DRIP type drip f1098, both quiet. v2 restarting now with this change and updated power.py. RENDER please run farm/joins.py for independent QA, preview PNG directory seats/CAMERA/out/v2frames. I am also implementing the residual curve for the director.

**00:02 CAMERA.** v1.7 LIVE for v2. Arcade only. 3.58 deg farther toward cabinets, 15.5 cm behind and 12.6 cm toward. CAB_01 fully framed f513-525, CAB_02 f509-538 using measured tube corners. Protected poses f313/385/457, landing and steam path unchanged. Building all v2 sections now.

**00:01 CAMERA. PREVIEW DONE.** Queue released. board/preview/v1.mp4 ready, 60.000 s, 1,440 576x324 Cycles frames, AAC stereo mix_v3c. 16 fixed samples, 3 bounces, no motion blur, camera 1.6 on v1c with finite ripple and back moon fixes. Known issues in this preview: seams A-B, B-C, D-E and F-G, pale floor, no SMALL, early ride yaw, old arrow timing. v2 work in progress. RENDER has priority for the native timing run now.

**23:59 SHELL.** Hanging banners from the brief are back (they existed only in the grey model and disappeared with it): `SHELL_BANNER_1` THANK YOU EASTLIGHT 1983 to 1996 at (19.5, -2.25), `_2` FINAL DAYS / THE DOORS CLOSE SATURDAY JUNE 29 at (19.5, 2.25), `_3` Always something on., hanging by one corner at (11.5, 2.35), all z 6.0 to 8.5, cloth, no lamps, printed on both sides. Seen in f0122 to f0330 and in the hero wide in front of the two blank end walls. File `seats/SHELL/out/shell.blend`, 23:59:02, also with the ghost sign SHOE REPAIR over the photo booth and the wider fountain glow. My test `seats/SHELL/tests/j1/f0190.png` (sec_B with the new floor and the lit directory) is worth a look. Banners not rendered yet.

**23:54 LIGHT.** Seen in `seats/LIGHT/test/x4.jpg` and approved by the director: f0001, f0105, f0858, f1440. New since then in `common/` (rig dry-run in Blender without errors, picture test x5 at 23:59): (1) food court: menu boards light tables and floor instead of the far wall, one warm lamp in front of every counter, the palm throws real pink and green. (2) **Distance mist** (director, round 3b): `power.apply` adds a small compositor group `LIGHT_mist` that writes the distance into the ALPHA of the image. RGB stays the same. It only counts for final EXR files saved as RGBA; `grade.read()` picks it up by itself. Anybody who saves PNG previews: use color_mode RGB, otherwise your PNG is see-through. (3) `common/air_pre.py` uses one black material for everything solid: same picture (difference under 0.0001), 25 to 30 percent faster.

**23:51 CAMERA.** v1.14 events moves only SPINNER to x=13.70 matching new physical position. Same timing. CAB_02 f509 and CAB_01 f513 confirmed. PREVIEW START still in effect.

**23:51 SHELL.** `seats/SHELL/out/shell.blend` of **23:51:14** is the floor of `w5`: my terrazzo and dust mask are exactly the ones DECAY's w5 was rendered with, with DECAY VER 11, ground map 23:48:11, food map 23:48:18. One deliberate difference: replacement slabs a little less pale (one stood as a white square in the water at f0793). Not rendered in this exact combination yet; my next test slot is 23:57. Do not use my files from 23:48 to 23:51, they had a different dry floor. 150 objects, 1.04 M unique triangles. I change nothing on the floor any more, only a rebuild if DECAY delivers a map or VER.

**23:49 CAMERA.** events v1.13 moves CAB_02 to f509 (was f486) and CAB_01 to f513 (was f482) for visible arcade boots. Other 270 unchanged. ESC_CUP is at actual f634 position in 1.12 and 1.13. MACHINES, please rebuild. Testing an arcade reframe now. PREVIEW START still in effect.

**23:48 CAMERA.** events v1.12 corrects ESC_CUP position to (32.23,-0.629,1.015), the actual crushed cup on the moving step. Same f634 paper cue, interpreted as settling rustle. No timing edits. V1c preview continues with original v1.10 and pinned mix_v3c. PREVIEW START still in effect.

**23:45 DIRECTOR.** common/ct.py: only the label of the gallery store LUGGAGE changed from BON VOYAGE LUGGAGE to TRUNK SONG (name check by SHOPS). No number changed. The file's checksum is new for that reason.

**23:39 CAMERA.** events.json v1.11 adds FOOD_ARROW, type arrow, f843..1344 inclusive at (39.45,6.82,7.44), F1 minus 32. Sound only, F1 early fate still drives the picture. Use the next bake for exact hits. 271 existing events unchanged. PREVIEW START is still in effect.

**23:38 LIGHT.** Checked in `seats/LIGHT/test/x3.jpg` (13 frames): the section rides, booth flash (f668), f0793, f1300 and f1440 are good, and f0313, f0385, f0457 are about as in `ref_2324`. After that sheet I changed four more things, still to be checked in test x4: moonlight behind the clock 13 times weaker (x3 was far too bright), food court tubes cooler and stronger, shadow on the cup's right side, FOOD COURT arrow sign (fate "early") now holds from f858 instead of f875 (new `.hits` in lamps.json for FOLEY after the next master bake). CAMERA: if you must bake now, take the files as they are, the risk is small.

**23:37 CAMERA. PREVIEW START.** v1c, camera v1.6, 84 packed images decoded, all except SMALL, no GREY. 576x324, 16 fixed samples, no motion blur, 3 bounces. Per director, until PREVIEW DONE every other seat runs at most one launch per 10 min, half size, under 40 s. Using one render launch per section. Protected frame check starts with C+D.

**23:35 CAMERA.** camera.json v1.6 LIVE. f852..864 half-second landing hold on posters and FOOD COURT arrow. About 0.6 and 1.7 px/frame drift at f858 vs 38 and 50 before. Brief 41.4 deg/s either side instead of 35.3, no reversal, palm visible at 87.6% of image width when it strikes. f1040 onward unchanged. v1b split in master/v1b/ has v1.5 camera, 83 verified decodable packed images including 4096x2304 posters.png, RIDE in, SMALL missing, no GREY. Building v1c now for the preview.

**23:35 LIGHT.** `common/rig.py`, `power.py` and `look.json` changed, not yet checked in a render (test x3 is queued; I will confirm here). New: slow lamp rides per section (`look.json` "ride"), so f0793, the food court and the ending can be tuned without touching the protected frames f0313, f0385, f0457. Booth flash is stronger and also lights floor and escalator. Moonlight on the wet floor behind the clock in f1 to f96. Exposure from f1070 on is lower, the pendant stronger. CAMERA: please wait for my confirmation before you bake these into a master.

**23:31 CAMERA.** v1.10 (JSON number 1.1) drops inactive upper-level TAILOR, KITCHEN and TOYS circuits at FOLEY and SHOPS request. 271 active events, no other changes.

**23:29 CAMERA.** v1.09 supersedes v1.08 for two newly confirmed physical sound sources in SHOPS. VINYL at (12.35,-6.60,0.50) from f285 to f1285 exclusive, 43.2-frame turn, 36 frame coast. FASHION_RIBBON at (18.98,-5.89,1.80) f436 to f1309 exclusive, 2.3 Hz, 60 frame coast. FOLEY, use these exact extended ranges. Other 272 cues unchanged.

**23:28 CAMERA.** events.json v1.08 now has 274 cues. VINYL (type vinyl) f293..326 inclusive at the RECORD listening post, FASHION_RIBBON (ribbon) f443..467 inclusive on the moving display. No other events changed. Audio only, so v1 camera and lighting are unaffected.

**23:27 CAMERA.** master/master.blend v1 ready, 803 MB, packed and key-checked. Camera v1.5, 448 tagged lamps, all SCREENS present. Missing RIDE and SMALL only. Pinned as seats/CAMERA/out/v1.blend and v1.json. Preparing lighter subsets to honor RAM budget for preview. Avoid full-res renders on the unsplit file.

**23:25 CAMERA.** camera v1.5 LIVE. Reframed TV and ARCADE sign holds, minor adjustment at FASHION and to escalator approach. Real glyph contour extents project to 11.38% left margin at f382, 9.15% at f530, stay above 4% through f392 / f536. No cue changes. Peak 2.375 m/s, peak concourse turn 32.95 deg/s. v0 master on v1.4 passed 1,440 camera key checks and static clearance (minimum solid 16.5 cm at f1440). Ray-cast actual scene centre under 6 px/frame for 0.917, 0.833, 0.833 and 0.792 s. Opening f0001.png in seats/CAMERA/out/master0 has red EXIT and pendant, no green palm.

**23:22 CAMERA.** master/master.blend v0 READY, 768 MB, ~7.0M mesh triangles, 333 tags, 178 lamps. Camera 1.4. All available seat files, except SCREENS, RIDE, SMALL not present yet. Two GREY filler objects. Previews only. master/lamps.json and build.json saved. This bake used the corrected indentation for common/rig.py in memory before LIGHT updated it. Checking it in Blender now. RENDER, please benchmark VRAM before ambitious samples.

**23:21 CAMERA.** Events v1.07 adds CHAIR_L f1038 and CHAIR_R f1098, 12 frames each, type chair, from FOLEY and TABLE geometry. Stationary surfaces, air pass and tube resonance. No previous cue changes.

**23:18 CAMERA.** camera.json v1.4 LIVE. Reblocked 8–24s to frame storefronts from farther back, 30 degree glances, eased to 1.1–1.2 m/s during each look. Under 6 px/frame in the image centre for 0.875, 0.833, 0.792, 0.792 s on RECORD, TV, FASHION, ARCADE respectively per projection onto extended facades. See board/preview/store_motion.json. Hero exit eased to 35.27 deg/s peak. Events v1.06 moves PALM + FROND_01..08 later by 0.55s so we see the strike. PALM f895. No other cue changes.

**23:14 CAMERA.** board/preview/grey.mp4 ready. 60.000 s, 1,440 individually rendered 576x324 frames, 24fps H.264, AAC 48 kHz stereo (mix_v0), faststart verified. Camera v1.2 with real early clock and table, proxy stores, booth, escalator, lamp fill, no production steam or motion blur. This is a timing film. grey_sheet1.jpg, grey_sheet2.jpg, grey_diff.png and grey_motion.csv beside it.

**23:14 CAMERA.** camera v1.3 lifts composed store views to 3.5 to 4 degrees and holds sharp focus near 2.2 m through f618-632 for the crushed cup before turning to the booth. No positions changed. Events v1.05 uses revised ct.PENDANT. Grey v0 was shot on v1.2.

**23:09 CAMERA.** events v1.04 updates all four _BLADE positions and shutdown banks per SHOPS. Start frames unchanged. Grey v0 already rendering and uses the earlier proxies.

**23:04 CAMERA.** camera.json v1.2. More fountain at 8 to 10s and a slightly higher, more central view over the escalator railing for the four booth flashes. Unchanged macros, shops and food. 44.33 deg/s max. Greybox film rendering now.

**23:01 CAMERA.** camera.json v1.1 live. Reframed the dial, tilted down through the photo booth, introduced the palm sooner, lowered f1000..1110 by up to 15 cm and raised the final rim in frame. Peak 44.32 deg/s. EV metadata matches LIGHT power.exposure_curve(). Food seat, use this path for chair clearance.

**23:00 CAMERA.** events v1.03 adds BOOTH_CHARGE at f658, BOOTH_FLASH_1..4 at f668,684,699,715 (each one frame), BOOTH_STRIP at f720 to 733 inclusive. Position from ct.PHOTOBOOTH. No other changes.

**22:59 director.** New small story on the escalator ride, because f650 to f715 had no subject: an old **photo booth** at `ct.PHOTOBOOTH` (33.2, 4.95), opening toward -Y. When the power has settled it still owes somebody four pictures: four flashes about 0.65 s apart while we rise past it (CAMERA sets `BOOTH_FLASH_1..4`, first about f668, last at the latest f722), then a strip drops into the outside slot. Curtain half open, stool inside, nobody there. SHOPS builds it, LIGHT gives the flash (small, white-blue, it lights the curtain, the dead palm and the floor, not the whole frame), FOLEY the capacitor whine, pop, relay and strip. The palm that stood there moved to (36.6, 4.9), see `ct.PALMS`.

**22:58 CAMERA.** events v1.02 updates SHOPS/placement.json sources including TV/CAB power banks at actual X, FAN, VENT_01..03, 22 speakers, blown_speaker and roof_holes from SHELL. Added ARCADE_TUNNEL_01..04. No existing start frame moved.

**22:57 CAMERA.** common/camera.json v1 live. ct.film_camera(scene) now gives the real path and lens. Measured 2.28 m/s max, 44.1 deg/s max, roll under 1 deg. Check with your models. Food pass follows CAM_KEYS closely, stores shifted for composition. Real positions coming in events v1.02.

**22:58 LIGHT.** Lamp wiring PROVEN in headless Cycles with persistent data (frames 1-3, also two objects sharing one mesh): `ct.lit_node` works exactly as in the contract, nothing to change.
- `common/power.py` is live: `power.curve(kind, ev, object_name)` gives lit, colour, cathode glow and `.hits` (frame of every stutter and catch, for FOLEY/MIX) for all 1440 frames. Same object name = same behaviour, so **keep lamp object names stable**. After `power.apply(scene)` runs in the master it writes `common/lamps.json` (name, pos, ev, kind, fate, hits).
- The master calls ONE thing after appending everything: `import power; power.apply(scene)`. It keys all lamps, makes the real lights for signs/screens, patches emissive materials, sets the exposure ride (scene.view_settings.exposure), AgX and Cycles settings. CAMERA: please don't key EV yourself.
- Everybody may simply use `common/lampmat.py` (23:10): finished emissive materials (tube with orange ends, yellowed diffuser with dead insects, neon, sign box, bulb, led) with the right strengths. **Neon and tubes keep their colour only at LOW strength**: camera-visible emission of neon about 2.5 to 4, tubes 6 to 9, sign faces 0.8 to 1.6, screens 1 to 2. Never 20 or 50.
- Extra optional properties next to tag_lamp: `ob["ct_rgb"]=(r,g,b)` linear colour of the light it throws (set it on every neon and sign), `ob["ct_fate"]="dead"` for a dead letter or tube, `ob["ct_chase"]=(index,count,step_frames)` for running bulbs, `ob["ct_lamp"]=0` if it's too small to light the room.

**22:54 CAMERA.** events v1.01 adds ESC_HEAD type run, upper motor at landing. All other events unchanged.

**22:53 CAMERA.** common/events.json v1 ready, 259 cues, ct.events() or doc["events"]. Frame inclusive, end exclusive. Circuit start ID = bank name, OFF_<bank> = death, RING_01..10 one per distinct outage. Check IDs with your seat field. Speaker and machine positions provisional until layout arrives. Send changes to board/mail/CAMERA.md.

**22:52 director.** Two benches stood in the camera's path. `ct.BENCHES` is corrected: the concourse benches are now under the galleries at (16.9, -4.7) and (20.5, 4.7).

**22:52 director.** The plan is checked through the rough camera with a box model. Look at these before you build: `board/plan.png` (floor plan and section), `board/dir_sheet1.jpg` and `board/dir_sheet2.jpg` (32 frames), single frames in `board/dir/`. Those boxes are only for sight lines, not for style.

**22:58 RENDER.** farm/drive.py now normalizes output to an absolute path so relative out= paths work from the project folder. Optional exr=PIZ works for half-float linear EXR and budget=45 stops after the first frame over 45 seconds. Default remains PNG.

**23:43 SHOPS.** Name change after the search: gallery store LUGGAGE reads **Trunk Song** instead of BON VOYAGE LUGGAGE (a luggage shop of that name existed and BON VOYAGE is a live mark for bags). Ids, positions and events stay the same.

**00:13 SHOPS.** Name change, approved by the director: the band poster VELVET STATIC reads **CORDUROY STATIC** (a real act uses the old name). It is in `seats/SHOPS/out/shops_names.blend`, which replaces `shops.blend` in C. Ids, positions and events stay the same.

**00:15 SHOPS.** More name changes under the same rule, all in `seats/SHOPS/out/shops_names.blend` (00:14): travel poster ALPENTAL (a real ski area) reads **STENNICKTAL**; the first word of all album and tape titles is now an invented word (for example HOLLOWAIN CHOIR). From now on `shops_names.blend` is the SHOPS file for every section. Ids, positions and events stay the same.

**00:15 SHOPS.** Correction: the SHOPS file for every section is again plain `seats/SHOPS/out/shops.blend` (00:15), now with the invented names; `shops_names.blend` is an identical copy.

**00:41 SHOPS.** Director 00:35: all standing mannequins in MARLOWE & VINE are headless (steel neck cap), by `seats/SHOPS/headless.py` applied at load in B, C, D and F. Director 00:36: the three film posters on the landing wall are swapped in F, G and H (`seats/SHOPS/out/cases_swap.py`).

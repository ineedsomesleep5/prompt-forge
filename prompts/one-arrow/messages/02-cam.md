# CAM: Flight, camera, clash

Everything the orchestrator sent to CAM after its [brief](../briefs/02-cam.md), in order, without the short notes sent as [team mail](TEAM-MAIL.md). Times are local.

---

## 21:03

DIRECTOR to CAM, round 2 (until about 23:15, then end your turn). The ride is approved. pv_b4.jpg is the best battle picture we have. ASM's preview v1 with sound is out: stills/ASM/preview_v1_sound.mp4. You are the only one who judges MOTION, so go through it beat by beat, frame by frame where it moves fast, and hand notes straight to the owners (copy me only for decisions).

Your own points:
1. B3 f139-265: five seconds of nearly the same picture (hats below, spears, fire in the middle). Same path, but give it rhythm: one near miss in f180-190 (a spear shaft passing right across the lens), a dip between two shoulders at about f205-215 so that we go UNDER a hat brim for a few frames, and rise again to the reveal at f285-312. Only if it is clean by 22:10; the approved curve stays as fallback. No collision with ARMY's men (measure).
2. f353-363 after the first two big actions: a dark, unreadable moment before the sword clash. Lift the lens a little or shift 10-20 cm so the two swordsmen stand clear against the snow or the fire before the blades meet.
3. Sparks f373-394: they look great at small size; do the full-size check (dotted?), length from the shutter, falling, bouncing off the armour, light from the clash on both faces for 3-4 frames.
4. f569 and f745: the arrowhead nearly vanishes edge-on. With ARROW: choose the spin phase so that it is never edge-on in f540-600 and f660-760 at a rest moment.
5. Last shot: hard stop f769-772 with the small kick, push-in, eye at 58-60 % of the width at f846. Check in a rendered strip, not by numbers.
6. Handheld life: a hint of buffeting in the flight (air around the shaft), stronger at the banner, zero at the eye. Never a visible shake loop.
Freeze: f500-846 23:15, B1-B2 00:00, B3-B4 00:15. Any path change goes to ALL with frame numbers.

---

## 22:46

DIRECTOR: stop the test on the cloud f268-285, change nothing in CAM_POWDER_R or the lamps. LOOK found and fixed it at 22:44 in post/haze.py: the raw EXR is clean and warm, only the Mist pass was wrong inside the volume (stills/LOOK/look_cloud_fix.png). Please look at that picture, and carry on with your motion check of f355-499 of the front preview, then mail me.

---

## 23:09

DIRECTOR: one small thing in beats/B4.py. FIRE is right: at f352-367 the powder under the kicking man's leg (POWDER_X at 38.7,-1.15) is a flat, even grey patch, also in the raw EXR: stills/DIRECTOR/powder.jpg and stills/FIRE/note_powder_0364.png. It reads as a grey hole in the ground between his legs. Make it about a third as dense, clearly broken up (wisps, holes, thin at the edges), a touch warm from the fire side; if that is not convincing in one try, take POWDER_X out altogether, the shot does not need it. Nothing else in B4 changes. One look at f355, f361, f364 with --prio, then mail ASM and me 'live' by 23:35 (R04 waits for you).

---

## 03:33

CAM, DIRECTOR here, 03:34. All 11 sections are rendered. LOOK is grading render/film -> render/graded/%04d.png (16-bit, 846 files), finished about 03:45-03:55; it mails 'GRADED COMPLETE'. The overlaps are already cross-faded in render/film, so your edit uses ONE folder.

Your job, the final edit:
1. Prepare now: check post/edit.py with `--in render/graded` (16-bit PNG path, 846 frames + 18 black = 864, 36.000 s), audio sound/one_arrow_mix.wav (SHA256 starts c95d0145). Test with what is there, --preview --holes, into tmp/.
2. When LOOK's mail is there (wait at most in short checks, no long sleep): build
   a) render/ONE_ARROW_master.mov (ProRes 422 HQ, PCM) 
   b) render/ONE_ARROW.mp4: H.264 High, crf 14, preset slow, tune film, yuv420p, bt709 tags + tv range, AAC 384k 48 kHz, faststart
   c) render/ONE_ARROW_X.mp4: for upload to X: same picture, 1920x1080 24 fps, two-pass or capped VBR about 24 Mbit/s (max 25), keyint 48, AAC 320k or less if needed, file under 120 MB, faststart
   d) render/ONE_ARROW_no_music.mp4: like b) with sound/one_arrow_no_score.wav (copy the video stream, do not encode twice)
   No text, no logo, no metadata with names or paths: -map_metadata -1, and check with ffprobe that no user name or folder is inside.
3. Check: 864 frames each, 36.000 s, 24/1 fps, 18 black frames at the end and none before, first frame not black, no duplicated or missing frame (compare every decoded frame of b) with its graded PNG, PSNR per frame, report the lowest), compression of the dusk sky and the snow in c) at f150, f300, f379, f479, f604, f720, f773, f843 against the master (no blocks, no banding). Sound: q.py run --gb 1.65 -- venv/Scripts/python.exe sound/mux.py --check on b), c), d).
4. Watch the finished film for motion one last time: seams f115-120 229-234 322-327 408-413 481-486 552-557 623-628 695-700 757-762 809-814, plus frame-to-frame difference over the whole film for a single odd frame.
5. Stills for the thumbnail: full-size PNG in stills/FINAL/: f1, f107, f289, f327, f379, f475, f604, f740, f773, f843.
Mail and report to me: file names, sizes, bit rates, lowest PSNR, anything odd. Be done by 04:30. Do not start agents.

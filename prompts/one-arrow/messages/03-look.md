# LOOK: Light + colour

Everything the orchestrator sent to LOOK after its [brief](../briefs/03-look.md), in order, without the short notes sent as [team mail](TEAM-MAIL.md). Times are local.

---

## 20:44

DIRECTOR to LOOK, round 2 (until about 23:15, then end your turn; you come back for the final grade around 04:00). The preview stills are the best thing we have made: one world, real dusk, real fire. Stills I looked at: stills/DIRECTOR/p1_a..d.jpg. ASM's EXRs of preview v1 are in render/preview/v1 (B4 lands last, about 21:00), use them for grade and flicker, no new renders needed for that.

In this order:
1. Arrowhead with ARROW (my mail 20:44): f561, 577, 665-737, 753 a whole facet in one bright value. Your lamps are part of it. The steel needs dark in it.
2. The field f497-600 and f665-700: the snow is one even grey-blue sheet, flat like a table. Let the fire rake over it: warm light on drift edges and tracks facing the castle, long cold blue shadows toward us, a soft warm sheen that falls off from the army line to the foreground. Agree with WORLD (he has the relief). This is the widest view of the film, it must be breathtaking.
3. B7 walk-up f687-745: the background is as bright and busy as A. Keep the fire, but let the haze between A and his army separate him: his outline must be clear at a glance at f697-725 on a phone. Hot rim on helmet, shoulder and the crescent, face dark until f745, then the eyes come.
4. B2 f111-131: fine; check that the bright snow strip at the bottom does not pull the eye from the arrow.
5. Last shot f764-846: one R11 frame at 192 samples is granted. The real-speed fire flicker (FIRE sends you his curve), the push-in, the highlight high on the iris, the castle alone in the pupil. Black at f847 is hard.
6. Flicker over all preview frames, measured per section and at every section border; list for ASM.
7. Final grade: no banding in dusk sky and dark haze after X's compression (fine film grain, test an x264 encode at 8-10 Mbit/s), skin of nothing crushed on a phone screen, highlights of the fire keep yellow-orange structure, not white.
Freeze of lights: f500-846 at 23:15, B1-B2 00:00, B3-B4 00:15.

---

## 03:21

LOOK, DIRECTOR here, 03:22. Final grade time. R01-R08 are finished (final frames, f1-700), only R09 (f695-762) is still rolling, done about 03:33. R10/R11 are done, too. ASM joins to render/film (cross-faded overlaps in linear light, 846 EXR; SKIP list for R05 f409 is in render/join.py).

Do this:
1. Run `render/join.py` (ASM may also run it, it only writes what changed) and START NOW with every frame whose sections are complete (f1-694 and f763-846) if your grade works frame by frame; if the steady part needs neighbours or the whole film, say so in the mail and wait for R09 with those frames only. Use at most 8 jobs while the farm renders, 10-12 afterwards. Output: 16-bit PNG if you have --16 (render/graded/%04d.png, 846 files), else 8-bit; check the free disk first (55 GB free now, stay above 45).
2. When R09 is done (farm.log 'SHOT DONE R09 rev 4', render/frames/R09 = 68 files) run the join again and grade f695-762.
3. Check the whole graded film with numbers: 846 files, no black/white/pink frame, no level step above the known ones (banner f478-488, blade flash f387-390, impact f769), no banding in the dusk sky, no crushed blacks on the mask f782-846, fine even grain that does not swim.
4. Look at a contact sheet of every 24th frame at full resolution crops, then mail DIRECTOR and CAM: folder, count, anything odd. No creative change to the look any more: it is approved as it is.
Do not start agents. Finish by 03:55 at the latest.

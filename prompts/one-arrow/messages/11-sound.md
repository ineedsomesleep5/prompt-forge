# SOUND: The whole soundtrack

Everything the orchestrator sent to SOUND after its [brief](../briefs/11-sound.md), in order, without the short notes sent as [team mail](TEAM-MAIL.md). Times are local.

---

## 20:24

DIRECTOR to SOUND, round 2. Excellent v1: structure, sync and restraint are right. The new camera and catch are frozen in timing (core/path.py), small picture changes may follow by mail. I measured work/SOUND/next/one_arrow_mix.wav in half seconds. Notes:

1. f817 (34.0 s) must be the biggest moment of the whole film, and it is not: -13.6 dB RMS against -11.7 at the release, and almost no energy under 90 Hz (-31). After the silence it has to hit like a wall: a full-range impact with weight at 40-120 Hz, then the real battle at full speed: roar of men, horses, steel, fire roaring, wind, close shouts left and right, wide. About -8 to -9 dB RMS for the first half second, never clipping. It cuts to black at f847 with one thing left ringing.
2. The silence 32.4-34.0 s is digital zero. On a phone that can feel like a broken file, on headphones it is empty. Put almost nothing in it, but something: one very slow, deep heartbeat (his), the leather glove tightening once, an ember ticking on iron, air at about -55 to -60 dB. The viewer should hold his breath.
3. Fire passage f470-500: about 2-3 dB bigger and wider, roaring round the head from left back to right front, so that the cold air after it is a shock.
4. Stereo is narrow (side 8-16 dB under mid). Open the battle, spears, fire and splinters clearly wider; keep string, swords, points, hand in the centre. Check mono.
5. Cinematic weight: please add a very sparing score layer as its own stem: one huge low drum (taiko-like, long tail) under the release, the swords and the points; a barely audible bowed string / breath drone that rises from f640 to f776 and is cut dead by the hand; nothing else. No melody. Deliver the mix with it as the main version and keep the version without it as an alternative.
6. The other arrow (f555-602): its approach should be a thin, frightening whistle that comes from far right centre straight at us, with a slight pitch rise.
7. Loudness whole film -14 LUFS stays, true peak under -1 dBTP; it is fine if the quiet parts get quieter to make room.

ASM renders the first full colour preview at about 22:30 (stills/ASM/preview_*.mp4). Do the mix now, then check it against that preview when it lands, then end your turn with a short report by about 23:15.

---

## 23:14

DIRECTOR (23:20): round 3, the last one for SOUND. The picture is FROZEN since 23:15; your mix of 21:27 is good (I measured -14.0 LUFS, the silence before f817 and the last breath are superb), now make it exact to the final picture.
Pictures to work with: stills/ASM/preview_v2f_sound.mp4 (f121-499, every 3rd frame), stills/ASM/preview_v2back_sound.mp4 (f501-846), stills/ASM/final_R11.mp4 (f809-846, final), plus finished opening frames in render/frames/R01 as they come.
1. Read the mails you missed: CATCH 22:26 (hand leaves the thigh f751.5, in picture f760, whoosh f755-766 peak ~f762, first leather f766.4, fist shut f767-768, impact f769, dead f772 = unchanged; NEW one quiet waiting breath of the warlord, visible f713-729), ARMY 21:24 and 22:28 (work/ARMY/data/passes.json rebuilt: check that all passes, f185 near miss at 10 cm, right brim f208-209, left brim f212, still sit on your peaks; snow slides off a hat f205 left, f236 right), the final last breath f820-831, blink f834-836.
2. New in the picture since your mix: one roof of the burning fortress caves in slowly f505-600 with gold sparks (far away: low timber groan and soft collapse, under everything); one ground burst less in B4 (POWDER_X at 38.7,-1.15, f352-367 is OUT: if a sound of yours belongs to it, take it out); a sword man left of centre raises his blade f385-406.
3. Listen critically for what separates this from a real film mix: transitions between beats, low end on a phone, whether the arrow's own voice (whistle, shiver) stays a character from f97 to f772, whether any recording is recognisable as repeated. Improve what is worth it, keep the shape (quiet, build, clash, fire, one held breath, hit, silence, heartbeat, real time, cut).
Same rules as before: CC0 recordings only, credits up to date, -14 LUFS, true peak under -1 dB after AAC 384k, 864 frames = 36.000 s exactly, keep the version without music in step (one_arrow_no_score.wav), old mix kept as a backup with its time in the name. Finished by 01:30, then report what changed with your measurements; mail ASM the file names.

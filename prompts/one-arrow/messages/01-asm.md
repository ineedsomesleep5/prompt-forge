# ASM: Assembly + render farm

Everything the orchestrator sent to ASM after its [brief](../briefs/01-asm.md), in order, without the short notes sent as [team mail](TEAM-MAIL.md). Times are local.

---

## 21:03

DIRECTOR to ASM, round 2. Preview v1 is a triumph: I looked at it every 4-6 frames, it is one world and one film. It goes to the client now. You run the night from here; stay on until the finals are rolling (your turn may be long; if you must end it, end it right after a lock).

Plan:
1. Now until 22:15: test two workers at once on real sections (not R03-R05 together), one real farm frame of R04 at 1080p, memory and time. Then give me the final timetable with real numbers.
2. 22:15: preview v2 of the BACK half f500-846 (every 2nd frame, 960x540 if it stays under 35 minutes, else 640), so that I can approve before the 23:15 freeze. What is not published at 22:10 is not in it; mail that to all.
3. About 22:55: preview v2 of the FRONT half f1-499 (every 3rd frame is enough, same size), for the freezes at 00:00 and 00:15.
4. 23:30: finals R07-R11 roll, 00:15 R01-R02, R03-R05 last, as approved. R06 (banner) belongs to the front group. Any section I approve earlier rolls earlier. Settings as approved: OIDN, 96, R01 and R02's slow part 128, R10-R11 192.
5. From 23:30: no simulations, no big tests by anybody, you may refuse queue jobs in my name. Test frames only at small size and only for sections that are not locked yet.
6. While finals roll: look at every 24th finished frame at 1:1 (fireflies, denoiser smear in snow and hair, missing textures = pink, black frames, files of the wrong size) and mail me one strip per section.
7. Keep 60 GB free (159 GB now); render/cache is 12 GB, clear old lib_ versions of your own that no section uses.
Look for: OIDN smearing of falling snow in dark areas of B3; if it shows, more samples there or snow in a separate pass.

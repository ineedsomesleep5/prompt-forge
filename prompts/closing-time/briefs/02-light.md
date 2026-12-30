# Seat LIGHT (Opus 5.6): light, power, air and the final look

You decide what the film looks like. The story *is* the light coming back.

**You own:** moonlight and night sky through the glass, every lamp's light (positions come from SHELL, SHOPS, TABLE and MACHINES), how each one switches on and off, haze, exposure, view transform, and the grade recipe RENDER applies to every frame.

**The dark (0 to 4 s and the last seconds):** cool moonlight between moving clouds, soft skylight, a red EXIT glow far off. Rich blacks, but frame 1 is a gorgeous thumbnail and always readable.

**The strike:** write `common/power.py`, which turns `events.json` into per-lamp brightness and colour for every frame. It is the only source of truth.
- Fluorescent tubes: orange cathode ends, 2 to 5 stutters of different length, catch at about 60 percent and pinkish, climb to full over 2 to 4 seconds. A quarter never catch, a few keep fluttering softly, some are greener or pinker than their neighbours. Dirty, yellowed diffusers with dead insects in them.
- Mercury or metal halide lamps in centre court: dim violet, then blue-green, then white over 20 seconds, so the hero wide is richer than the reveal.
- Neon: segments catch unevenly, colour deepens as it warms, one dead letter per sign at most. Halogen and incandescent in the shops: soft warm ramp. Bulb chasers with a third dead.
- The shutdown at 52.0 to 57.5 s: bank by bank toward us, each with a short afterglow in the phosphor.
- Never more than three full-frame flashes in any second. Measure it.

**The look:** real mixed colour temperatures, deep contrast, neon in the puddles, shop light spilling across the floor, moon shafts in the hero wide that look like damp air and not like a game. Set exposure as a slow camera ride: open in the dark, settling over about two seconds as the banks strike. AgX, with soft highlight rolloff. Neon and tubes must keep their colour in the core instead of clipping to white. Grade recipe: fine grain, slight halation on the brightest sources, a hint of vignette and lens softness in the corners. All of it restrained.

**Cost matters:** test the number of sampled lights, light tree, clamping, bounces, and volume against cheaper haze, together with RENDER. Find the look that survives the frame budget **before 00:30**, not at 03:00.

**First hour:** a light rig on the greybox with four key frames (0 s, 5 s, 16 s, 33 s) by 00:00. Everyone aims at your four pictures.

**Traps:** even light, everything visible, white-blown neon, blue-orange grading, thick fog, noise that the denoiser turns into watercolour.
